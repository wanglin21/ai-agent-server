import pytest

from app.model.UserModel import user_cache, PublicUser


# 测试 user_cache 实例的属性是否正确初始化
@pytest.mark.asyncio
async def test_user_cache_attributes():
  await user_cache.refresh_cache("lisi")
  user_dict = await user_cache.get_cache("lisi")
  user_obj = PublicUser.to_obj(user_dict)
  assert user_obj is not None
  assert user_obj.username == "lisi"
  assert user_obj.full_name == "李四"
