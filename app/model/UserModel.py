from enum import Enum

from sqlmodel import Field

from app.model.BasicModel import BasicModel
from app.utils.redis_cache import RedisCache


# 用来约束/校验用户对象中的valid字段值
class UserValidStatus(str, Enum):
  """
  用户状态枚举
  """
  Y = 'Y'
  N = 'N'


# 后端将用户信息返回给前端的时候的用户数据对象类型
class PublicUser(BasicModel):
  username: str = Field(..., description="用户名")
  full_name: str = Field(..., description="用户名称")
  email: str = Field(..., description="邮箱")
  valid: UserValidStatus | None = Field(default='N', description="用户状态")


# 私有的，仅供后端使用的用户实体类
# 对数据库表pl_user做增删改查的实体类
# 返回值的时候， publicUser = PublicUser.to_obj(privateUser.to_dict()), 返回给前端用户数据对象 publicUser
class PrivateUserModel(PublicUser, table=True):
  __tablename__ = "pl_user"
  # 密文密码，不允许返回给前端
  hash_password: str = Field(..., description="密码")

  # 表示这个用户负责的项目列表
  # projects: list["ProjectModel"] = Relationship(back_populates="leader_relationship")

  # 表示用户发起的审批单
  # apply_approve_list: list["ApproveModel"] = Relationship(back_populates="apply_user")


# 注册用户账户的时候的一个请求参数类型
class RegistryUserSchema(PublicUser):
  password: str = Field(..., description="密码")


user_cache = RedisCache(
  cache_key="user",
  clazz=PrivateUserModel,  # 查的那张表
  clazz_attr=PrivateUserModel.username,  # 查的是那个字段
)
