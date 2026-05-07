import pytest

from app.utils.get_local_ips import get_local_ips

@pytest.mark.asyncio
async def test_get_local_ips_return_not_empty():
  ips = get_local_ips()
  print(ips)
  assert len(ips) > 0
