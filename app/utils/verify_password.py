from fastapi import HTTPException


def verify_password(pwd: str):
  if pwd != '123456':
    raise HTTPException(status_code=401, detail="密码错误")
  return True
