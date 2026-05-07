from sqlmodel import Field

from app.model.BasicModel import BasicModel


class UserLoginLogsModel(BasicModel, table=True):
  __tablename__ = "pl_user_login_logs"

  host: str | None = Field(default=None, description="用户登录的IP地址")
  address: str | None = Field(default=None, description="用户登录的IP地址转化成具体物理地址")
