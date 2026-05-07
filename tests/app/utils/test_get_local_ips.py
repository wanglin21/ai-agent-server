import pytest

from app.config.env import env
from app.utils.get_local_ips import get_local_ips


@pytest.mark.asyncio
async def test_get_local_ips_return_list():
  print(env)
  ips = get_local_ips()
  print(ips)
  assert isinstance(ips, list)
