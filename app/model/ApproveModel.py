from sqlmodel import Field

from app.model.BasicModel import BasicModel
from app.utils.model_utils import FormattedDecimal


class ApproveModel(BasicModel, table=True):
  __tablename__ = "pl_approve"

  title: str | None = Field(default=None, description="审批标题")
  description: str | None = Field(default=None, description="审批描述信息")
  status: str | None = Field(default=None, description="审批状态")
  amount: FormattedDecimal | None = Field(default=None, description="审批金额")

  user_id: str | None = Field(default=None, description="当前审批人id")
  logs: str | None = Field(default=None, description="审批日志")
  approve_from: str | None = Field(default=None, description="审批单来源类型")

  llm_flag: int | None = Field(default=None, description="LLM审核结果标识")
  llm_reason: str | None = Field(default=None, description="LLM审核不通过原因")

  proj_id: str | None = Field(default=None, description="所属项目id")
  # project: "ProjectModel" = Relationship(back_populates="approve_list")

  apply_user_id: str | None = Field(default=None, description="申请人的id")

  # 审批单的申请人（发起人）
  # apply_user: "PrivateUserModel" = Relationship(back_populates="apply_approve_list")
