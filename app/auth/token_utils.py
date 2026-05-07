import time
from datetime import datetime, timedelta, timezone
from typing import TypeAlias, Literal, TypedDict

from app.auth.crypt_utils import crypt_utils, CryptUtils, TokenPayload, AccessTokenType


class TokenUtils:
  def __init__(self, _crypt_utils: CryptUtils):
    self.crypt_utils = _crypt_utils

  def create_token(
    self,
    username: str,
    token_type: AccessTokenType,
    expires_delta: timedelta
  ) -> str:
    return self.crypt_utils.jwt_encode({
      "username": username,
      "token_type": token_type
    }, expires_delta)

  def decode_token(self, token: str) -> TokenPayload | None:
    return self.crypt_utils.jwt_decode(token)


token_utils = TokenUtils(crypt_utils)
