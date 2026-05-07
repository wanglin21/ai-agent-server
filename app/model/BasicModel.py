import json
from datetime import datetime, timezone, timedelta, date
from typing import Any

from pydantic import ConfigDict
from sqlmodel import SQLModel, Field

from app.utils.model_utils import to_camel, format_datetime_to_string, format_date_to_string

# 定义北京时区（UTC+8）
beijing_timezone = timezone(timedelta(hours=8))

# 定义获取当前北京时区时间的匿名函数，用于默认值生成
current_datetime = lambda: datetime.now(beijing_timezone)


class BasicSchema(SQLModel):
  # Pydantic V2 的模型配置
  model_config = ConfigDict(
    alias_generator=to_camel,  # 使用 to_camel 函数生成别名
    populate_by_name=True,  # 允许通过原始字段名（snake_case）赋值
    extra='ignore',  # 忽略模型中未定义的额外字段，避免验证失败
    json_encoders={
      datetime: format_datetime_to_string,  # 为 datetime 类型指定自定义的 JSON 编码器
      date: format_date_to_string  # 为 date 类型指定自定义的 JSON 编码器
    }
  )

  # 将实例对象转化成字典对象
  def to_dict(self, **kwargs) -> dict[str, Any]:
    return json.loads(self.model_dump_json(by_alias=True, **kwargs))

  # 将字典转化为SqlModel子类实例对象
  @classmethod
  def to_obj(cls, json_data: dict):
    return cls.model_validate(json_data)


class BasicModel(BasicSchema):
  id: str | None = Field(default=None, primary_key=True, description="唯一标识，编号")
  created_at: datetime = Field(default_factory=current_datetime, description="创建时间")
  updated_at: datetime = Field(default_factory=current_datetime, description="更新时间")
  created_by: str | None = Field(default=None, description="创建人id")
  updated_by: str | None = Field(default=None, description="更新人id")
