import pytest


@pytest.mark.asyncio
async def test_get_async_session(client):
  print("client", client)
  resp = await client.get('/test')
  resp_dict = resp.json()

  assert resp_dict.get("message", None) == "Hello World"
