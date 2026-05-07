import logging
from datetime import timedelta

from fastapi import HTTPException
from sqlmodel import select
from starlette import status
from starlette.requests import Request

from app.auth.crypt_utils import crypt_utils
from app.auth.token_utils import token_utils
from app.config.env import env
from app.model.UserLoginLogsModel import UserLoginLogsModel
from app.model.UserModel import PrivateUserModel, UserValidStatus, PublicUser
from app.utils.mysql_utils import AsyncSessionDep, async_session
from app.utils.next_id import next_id


class AuthUtils:

  # 验证账号密码登录
  # 登录动作
  async def authenticate_user(
    self,
    username: str,
    password: str,
    session: AsyncSessionDep) -> PublicUser:
    # 验证用户名以及密码
    query = select(PrivateUserModel).where(PrivateUserModel.username == username)
    result = await session.execute(query)
    user_obj: PrivateUserModel | None = result.scalars().first()

    if not user_obj:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"用户{username}不存在")

    if user_obj.valid != UserValidStatus.Y:
      # 账号没有激活或者被禁用了
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"用户{username}未激活")

    if env.server_verify_pwd:
      if not crypt_utils.verify_password(password, user_obj.hash_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"用户{username}密码错误")

    public_user = PublicUser.to_obj(user_obj.to_dict())

    return public_user

  # 创建用户登录日志
  async def create_login_logs(self, public_user: PublicUser, request: Request):
    try:
      async with async_session() as session:
        login_logs_obj = UserLoginLogsModel(
          id=await next_id(),
          host=request.client.host,
          address="",
        )
        session.add(login_logs_obj)
        await session.commit()
    except Exception as e:
      logging.error(f"创建登录日志失败: {e}")

  # 创建访问token
  async def create_access_token(self, public_user: PublicUser):
    # 访问token
    access_token = token_utils.create_token(
      username=public_user.username,
      token_type='access',
      expires_delta=timedelta(seconds=env.jwt_access_token_expire_seconds)
    )
    # 访问token过期时间
    # -3 表示前端应该提前3s就开始刷新访问token
    # 提前量说明：比如后端16:40:00过期；
    # 16:39:59 这个发起请求，对于前端来说token还是有效的；
    # 但是当请求到达后端，由于网络延迟之类的原因，可能此时已经是：16:40:01，token已经过期
    access_expires = (env.jwt_access_token_expire_seconds - 3) * 1000
    return access_token, access_expires

  # 创建刷新token
  async def create_refresh_token(self, public_user: PublicUser):
    refresh_token = token_utils.create_token(
      username=public_user.username,
      token_type='refresh',
      expires_delta=timedelta(seconds=env.jwt_refresh_token_expire_seconds)
    )
    refresh_expires = (env.jwt_refresh_token_expire_seconds - 3) * 1000
    return refresh_token, refresh_expires

  # 创建登录token
  async def create_login_token(self, public_user: PublicUser, request: Request):
    # 创建登录日志
    await self.create_login_logs(public_user, request)

    access_token, access_expires = await self.create_access_token(public_user)
    refresh_token, refresh_expires = await self.create_refresh_token(public_user)

    return {
      "result": public_user,
      "access_token": access_token,
      "access_expires": access_expires,
      "refresh_token": refresh_token,
      "refresh_expires": refresh_expires
    }


auth_utils = AuthUtils()
