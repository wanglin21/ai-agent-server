import pytest
from decimal import Decimal
from datetime import datetime, timezone, timedelta

beijing_timezone = timezone(timedelta(hours=8))


@pytest.mark.asyncio
async def test_search_basic(client):
  """测试基本查询 - 不带任何过滤条件"""
  resp = await client.post('/general/llm_demo/search', json={})
  assert resp.status_code == 200
  resp_dict = resp.json()
  print(f"resp_dict ==>> {resp_dict}")
  assert "list" in resp_dict
  assert isinstance(resp_dict["list"], list)


@pytest.mark.asyncio
async def test_search_with_full_name(client):
  """测试按名称模糊查询"""
  resp = await client.post('/general/llm_demo/search', json={
    "fullName": "张三"
  })
  assert resp.status_code == 200
  resp_dict = resp.json()
  print(f"resp_dict ==>> {resp_dict}")

  assert resp_dict.get("list", [])[0].get('id', None) == "001"
