import logging
from datetime import timedelta
from tokenize import TokenInfo
from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi.params import Depends, Query
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlmodel import select, Field
from starlette import status
from starlette.requests import Request
from starlette.responses import JSONResponse, RedirectResponse

from app.auth.auth_utils import auth_utils
from app.auth.crypt_utils import crypt_utils, TokenPayload
from app.auth.token_utils import token_utils
from app.config.env import env
from app.model.BasicModel import BasicModel
from app.model.UserModel import RegistryUserSchema, PrivateUserModel, PublicUser, user_cache
from app.utils.mysql_utils import AsyncSessionDep
from app.utils.next_id import next_id


def add_auth_route(app: FastAPI):
  @app.post('/registry')
  async def _registry(body: RegistryUserSchema, session: AsyncSessionDep):
    # 先验证密码强度
    is_valid, valid_msg = validate_password_strength(body.password)
    if not is_valid:
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=valid_msg)

    # 检查用户名和邮箱是否已经被注册过了
    query = select(PrivateUserModel).where(
      (PrivateUserModel.username == body.username) |
      (PrivateUserModel.email == body.email)
    )
    result = await session.execute(query)
    user_obj: PrivateUserModel | None = result.scalars().first()

    if user_obj:
      logging.warning(f"用户{body.username}或者邮箱{body.email}已经被注册过了")
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名或者邮箱已经存在")

    user_obj = PrivateUserModel(
      id=await next_id(),
      username=body.username,
      full_name=body.full_name,
      email=body.email,
      hash_password=crypt_utils.hash_password(body.password),
      valid='N'
    )

    session.add(user_obj)
    await session.commit()
    await session.refresh(user_obj)
    public_user = PublicUser.to_obj(user_obj.to_dict())

    # 用来激活用户账号
    verify_token = token_utils.create_token(
      username=user_obj.username,
      token_type='verify',
      # 短，就得定期清理已经过期但是没有激活的用户账号
      # 长，会有很多没有激活的僵尸账号
      expires_delta=timedelta(days=7)
    )

    return {
      # 这个用户信息可以不返回，这里返回只是为了我们调试方便
      "result": public_user,
      # 应该把这个激活账号的访问地址，发送到用户邮箱
      # 因为我们没有条件开通邮箱服务，所以直接把激活地址返回给钱前端
      "valid_url": f"{env.server_verify_path}?token={verify_token}",
    }

  @app.get('/verify')
  async def _verify(
    session: AsyncSessionDep,
    token: str = Query(..., description="激活账号的验证token"),
  ):
    token_payload: TokenPayload | None = token_utils.decode_token(token)
    if not token_payload:
      raise HTTPException(status_code=400, detail="token无效或者已经过期")

    username = token_payload.get('username')

    query = (select(PrivateUserModel)
             .where(PrivateUserModel.username == username)
             # with_for_update() 开启悲观锁，防止并发更新
             .with_for_update())

    result = await session.execute(query)
    user_obj: PrivateUserModel | None = result.scalars().first()

    if not user_obj:
      raise HTTPException(status_code=404, detail="用户不存在")

    if user_obj.valid == 'Y':
      return JSONResponse(status=status.HTTP_200_OK, content={"detail": "用户已经激活"})

    username = user_obj.username
    logging.info(f"激活账号: {username}")
    user_obj.valid = 'Y'
    session.add(user_obj)
    await session.commit()
    await session.refresh(user_obj)

    public_user = PublicUser.to_obj(user_obj.to_dict())
    await user_cache.save_cache(key=user_obj.username, value=public_user.to_dict())
    return RedirectResponse(url=env.server_login_path)

  @app.post("/login")
  @app.post("/token")
  async def _login(
    request: Request,
    session: AsyncSessionDep,
    form_data: OAuth2PasswordRequestForm = Depends()
  ):
    if not form_data.password:
      raise HTTPException(status_code=400, detail="密码不能为空")

    user = await auth_utils.authenticate_user(
      form_data.username,
      form_data.password,
      session
    )

    return await auth_utils.create_login_token(user, request)

  class RefreshBodySchema(BasicModel):
    refresh_token: str = Field(..., description="刷新token")

  @app.post('/refresh')
  async def _refresh(
    session: AsyncSessionDep,
    body: RefreshBodySchema,
  ):
    refresh_token = body.refresh_token
    token_payload: TokenPayload | None = token_utils.decode_token(refresh_token)

    if not token_payload:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="token无效或者已经过期")

    if token_payload.get('token_type') != "refresh":
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="token类型不正确")

    # /*---------------------------------------验证用户信息-------------------------------------------*/
    query = (select(PrivateUserModel)
             .where(PrivateUserModel.username == token_payload.get('username')))
    result = await session.execute(query)
    user_obj: PrivateUserModel | None = result.scalars().first()
    if not user_obj:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")

    if user_obj.valid != 'Y':
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户未激活")

    access_token, access_expires = await auth_utils.create_access_token(user_obj)
    return {
      "access_token": access_token,
      "access_expires": access_expires,
    }

  @app.post('/users/me')
  @app.get('/users/me')
  async def _me(request: Request):
    return request.state.user


def validate_password_strength(password: str) -> tuple[bool, str]:
  """验证密码强度"""
  if len(password) < 8:
    return False, "密码长度至少为8位"
  if not any(c.isupper() for c in password):
    return False, "密码必须包含至少一个大写字母"
  if not any(c.islower() for c in password):
    return False, "密码必须包含至少一个小写字母"
  if not any(c.isdigit() for c in password):
    return False, "密码必须包含至少一个数字"
  return True, ""
