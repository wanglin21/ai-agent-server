import pytest
from fastapi import HTTPException

from app.utils.verify_password import verify_password


@pytest.mark.asyncio
async def test_verify_password():
  flag = verify_password("123456")
  assert flag == True


@pytest.mark.asyncio
async def test_verify_password():
  with pytest.raises(HTTPException):
    verify_password("12345")
