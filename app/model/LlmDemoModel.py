from decimal import Decimal

from sqlmodel import Field

from app.model.BasicModel import BasicModel
from app.utils.model_utils import FormattedDatetime, FormattedDate, FormattedDecimal


class LlmDemoModel(BasicModel, table=True):
  __tablename__ = "llm_demo"

  full_name: str | None = Field(default=None, description="用户名称")
  datetime_start: FormattedDatetime | None = Field(default=None, description="开通会员时间")
  datetime_end: FormattedDatetime | None = Field(default=None, description="会员截止到期时间")
  birthday: FormattedDate | None = Field(default=None, description="生日")
  amount: FormattedDecimal | None = Field(default=Decimal(0), description="金额")

  # 要不要做成标准字段？待定，要不要每个用户互斥更新表记录；
  # 结论：不做成标准字段，因为我们用户，前端在更新字段值的时候，是按变更的字段进行更新；所以我们不需要互斥更新；
  # 我们前端是按需更新，只更新变化的字段，不更新的字段不会发送给后端。
  # js, python： { id, remarks }

  # 只要是按需更新，就可以不需要这个version来互斥更新记录
  # 只要不是按需更新（全量更新），那么就需要这个version来互斥更新记录
  # { id:'002', 'datetime_start':'01-01', 'datetime_end':'01-02' }
  # A 用户修改  datetime_start, birthday -> update body { id, datetime_start(new), datetime_end(old), birthday(new),  }
  # B 用户修改  datetime_end, birthday ->   update body { id, datetime_start(old), datetime_end(new), birthday(new),  }
  # A 先更新， B后更新 -> B没有修改的 datetime_start 把A的修改给覆盖掉了；

  # 全量更新 + version互斥控制：
  # 用了互斥锁之后，用户体验会比较差，会经常出现一个用户编辑完数据之后，发现数据被被人改过了，然后需要把编辑的信息撤销，刷新数据，重新编辑，再提交编辑；
  version: int = Field(default=0, description="版本号")  # 约定，每次更新记录的时候，version += 1

  # 按需更新
  # 用户之间的更新只会提交自己变更的字段值，如果有冲突的字段值就覆盖；
