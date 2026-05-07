import asyncio
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import aliased
from sqlmodel import Field, select

from app.model.ApproveModel import ApproveModel
from app.model.BasicModel import BasicModel
from app.model.UserModel import PrivateUserModel
from app.utils.model_utils import FormattedDecimal
from app.utils.mysql_utils import async_session


class ProjectModel(BasicModel, table=True):
  __tablename__ = "pl_project"

  name: str | None = Field(default=None, description="项目名称")
  description: str | None = Field(default=None, description="项目描述")
  budget: FormattedDecimal = Field(default=Decimal(0), description="项目预算金额")

  leader_id: str | None = Field(default=None, description="项目负责人ID")


if __name__ == "__main__":
  async def main():

    # 示例，用ORM的方式执行一个带统计查询，支持筛选排序，并且能够自动映射填充字段值的写法示例

    # 统计审批表的子查询
    approve_sub_query = (
      select(
        ApproveModel.proj_id,
        func.coalesce(
          func.sum(ApproveModel.amount),
          Decimal(0)
        ).label("spent")
      ).where(ApproveModel.status == "approved")
      .group_by(ApproveModel.proj_id)
      # 标记成一个子查询
      .subquery()
    )

    approve_sub_query_alias = aliased(approve_sub_query, name="approve_sub_query_alias")

    mian_project_query = (
      select(
        ProjectModel,
        PrivateUserModel.full_name.label("leader_name"),
        approve_sub_query_alias.c.spent,
        ProjectModel.budget - approve_sub_query_alias.c.spent
      )
      .outerjoin(PrivateUserModel, ProjectModel.leader_id == PrivateUserModel.id)
      .outerjoin(approve_sub_query_alias, approve_sub_query_alias.c.proj_id == ProjectModel.id)
    )
    async with async_session() as session:
      # 按照已花费金额降序排序
      # mian_project_query = mian_project_query.order_by(approve_sub_query_alias.c.spent.desc())
      mian_project_query = mian_project_query.order_by(
        (ProjectModel.budget - approve_sub_query_alias.c.spent).desc()
      )
      mian_project_query = mian_project_query.where(
        (ProjectModel.budget - approve_sub_query_alias.c.spent) > 500000
      )

      result = await session.execute(mian_project_query)
      rows = result.all()

      for row in rows:
        project_obj: ProjectModel = row[0]
        leader_name = row[1]
        spent = row[2]
        balance = row[3]
        data_dict = {
          # 自动地帮我们做字段映射
          **project_obj.to_dict(),
          "proj_name": project_obj.to_dict().get('name', None),
          "leader_name": leader_name,
          "spent": spent,
          "balance": balance
        }
        print(data_dict)
        print("/*---------------------------------------separator-------------------------------------------*/")


  asyncio.run(main())
