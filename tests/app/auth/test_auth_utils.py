import pytest
from fastapi import HTTPException

from app.auth.auth_utils import auth_utils
from app.utils.mysql_utils import AsyncSessionDep


@pytest.mark.asyncio
async def test_authenticate_user_success(db_session: AsyncSessionDep):
  public_user = await auth_utils.authenticate_user(username='zhangsan', password='123456', session=db_session)
  assert public_user and public_user.username == 'zhangsan'


@pytest.mark.asyncio
async def test_authenticate_user_wrong(db_session: AsyncSessionDep):
  with pytest.raises(HTTPException):
    public_user = await auth_utils.authenticate_user(username='zhangsan', password='12345', session=db_session)
    print(f"public_user -->> {public_user}")
