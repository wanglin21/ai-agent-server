import logging
from datetime import datetime, timedelta, timezone
from typing import TypedDict, TypeAlias, Literal

import jwt
from passlib.context import CryptContext

from app.config.env import env

# token的类型：
# access用于接口认证；
# refresh用于刷新access token；
# verify用于激活用户账号；
# api用于API接口认证
AccessTokenType: TypeAlias = Literal["access", "refresh", "verify", "api"]


# /*@formatter:off*/
class TokenPayload(TypedDict):
  username: str                   # 用户名信息
  exp: datetime                   # token过期时间
  token_type: AccessTokenType     # token的类型
# /*@formatter:on*/

class CryptUtils:
  def __init__(
    self,
    jwt_secret_key: str,
    jwt_algorithm: str
  ):
    self.jwt_secret_key = jwt_secret_key
    self.jwt_algorithm = jwt_algorithm
    self.crypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

  # 将明文密码加密成密文密码
  def hash_password(self, plain_password: str) -> str:
    return self.crypt_context.hash(plain_password)

  def verify_password(self, plain_password: str, hashed_password: str):
    return self.crypt_context.verify(plain_password, hashed_password)

  # 将字典对象编码成为token字符串
  # payload = { "username":"zhangsan", "token_type":"access | refresh | verify | api" }
  # payload经过jwt编码之后，会变成一个很长的随机秘钥：token -->> eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibm
  # api token 是给dify插件用的；
  # 黑客只要没有得到我们的 签名秘钥jwt_secret_key，就无法实现解码token，以及伪造payload编码成token调用我们的接口
  # 签名秘钥泄漏怎么办？重新生成签名秘钥，重启后端服务就好了。代价所有用户都需要重新登录；
  def jwt_encode(self, payload: dict, expires_delta: timedelta):
    payload['exp'] = datetime.now(timezone.utc) + expires_delta
    return jwt.encode(payload, self.jwt_secret_key, algorithm=self.jwt_algorithm)

  # 将token字符串解码成为字典对象
  def jwt_decode(self, token: str) -> TokenPayload:
    try:
      return jwt.decode(token, self.jwt_secret_key, algorithms=[self.jwt_algorithm])
    except jwt.exceptions.ExpiredSignatureError as e:
      logging.warning(f"JWT Token已经过期: {e}")
      return None
    except jwt.exceptions.InvalidTokenError as e:
      logging.warning(f"JWT Token不正确: {e}")
      return None
    except Exception as e:
      logging.warning(f"JWT Token解析失败: {e}")
      return None


crypt_utils = CryptUtils(
  jwt_secret_key=env.jwt_secret_key,
  jwt_algorithm=env.jwt_algorithm
)
