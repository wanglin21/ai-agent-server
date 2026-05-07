# 专门对实体类缓存读写的一个工具类
import json
import logging
from typing import Optional

import redis.asyncio as redis
from sqlalchemy.orm import InstrumentedAttribute
from sqlmodel import select

from app.model.BasicModel import BasicModel
from app.utils.mysql_utils import async_session
from app.utils.redis_lock import get_redis_lock
from app.utils.redis_utils import redis_utils

# 标识，用于区分没有值还是没有缓存
CACHE_KEY_NOT_EXIST = "__CACHE_KEY_NOT_EXIST__"  # 表示没有缓存
CACHE_VALUE_NULL = "__CACHE_VALUE_NULL__"  # 表示没有值


class RedisCache:
  def __init__(
    self,
    # /*@formatter:off*/
    cache_key: str,                   # 缓存的key前缀
    clazz: type[BasicModel],          # 查的那张表
    clazz_attr: InstrumentedAttribute,# 查的是那个字段
    ttl: int = 3600,                  # 缓存的默认过期时间
    null_ttl: int = 60,               # 空值的缓存过期时间
    # /*@formatter:on*/
  ):
    self.cache_key = cache_key
    self.clazz = clazz
    self.clazz_attr = clazz_attr
    self.ttl = ttl
    self.null_ttl = null_ttl

  # 去最新的数据
  async def get_from_mysql(self, item_key: str) -> Optional[dict]:
    print(f"===========>>>>>>>>>>>> get_from_mysql")
    async with async_session() as session:
      logging.info("get_from_mysql", item_key)
      query = select(self.clazz).where(self.clazz_attr == item_key)
      result = await session.execute(query)
      obj = result.scalar_one_or_none()
      return obj.to_dict() if obj else None

  async def get_from_redis(self, key: str, redis_client: redis.Redis) -> str | None:
    # 业务规定，从redis取出来的一定是字符串，即使对象我们会转化成json字符串
    # 字符串有三种情况：
    # 1. None               return  CACHE_KEY_NOT_EXIST
    # 2. CACHE_VALUE_NULL   return  CACHE_VALUE_NULL
    # 3. json 字符串         return  json 字符串
    json_string = await redis_client.get(key)
    if json_string is None:
      # 这里是没有缓存
      return CACHE_KEY_NOT_EXIST
    if json_string == CACHE_VALUE_NULL:
      # 表示没有值（数据库里边也没有值）
      return CACHE_VALUE_NULL
    return json_string

  # 负责解析redis返回的结果
  def _parse_redis_result(self, result) -> dict | None:
    if result == CACHE_VALUE_NULL:
      # 值是空的
      return None
      # 值不是空的
    return json.loads(result)

  # 获取缓存
  async def save_cache(self, key: str, item_dict: dict | None, redis_client: redis.Redis) -> dict | None:
    if item_dict is None:
      # 2. CACHE_VALUE_NULL
      await redis_client.set(key, CACHE_VALUE_NULL, ex=self.null_ttl)
      return None

    # 3. JSON 字符串
    # 剔除掉值为None的字段
    value = {k: v for k, v in item_dict.items() if v is not None}
    await redis_client.set(key, json.dumps(value, ensure_ascii=False), ex=self.ttl)
    return value

  async def get_cache(self, item_key: str):

    # 缓存的key
    key = f"{self.cache_key}:{item_key}"

    async with redis_utils.get_redis_connection() as redis_client:
      # result 有三种情况
      # 1. CACHE_KEY_NOT_EXIST
      # 2. CACHE_VALUE_NULL
      # 3. JSON 字符串
      result = await self.get_from_redis(key, redis_client)
      if result != CACHE_KEY_NOT_EXIST:
        # 有缓存
        # 2. CACHE_VALUE_NULL     return None
        # 3. JSON 字符串           return json.dumps(result)
        return self._parse_redis_result(result)

      async with get_redis_lock(lock_key=f"lock:{key}", redis_client=redis_client):
        # 这里开始拿到了分布式锁

        # 还需要在先检查一遍缓存（原因一会解释）
        # 刚刚A，B，C任务的情况；
        # A 执行11s，但是锁最大占用时间是10s；
        # A 没执行结束，但是已经把表数据写到缓存里边了
        # B 拿到锁之后的1S，A才结束；B在读这个redis的时候，这个redis可能已经被A把数据写进入（不是锁，是clazz表数据）
        result = await self.get_from_redis(key, redis_client)
        if result != CACHE_KEY_NOT_EXIST:
          return self._parse_redis_result(result)

        # 1. CACHE_KEY_NOT_EXIST
        item_dict: dict | None = await self.get_from_mysql(item_key)
        await self.save_cache(key, item_dict, redis_client)
        return item_dict

  # 刷新缓存
  async def refresh_cache(self, item_key: str):
    key = f"{self.cache_key}:{item_key}"
    async with redis_utils.get_redis_connection() as redis_client:
      value = await self.get_from_mysql(item_key)
      return await self.save_cache(key, value, redis_client)

# if __name__ == '__main__':
#   async def main():
#     _user_cache = RedisCache(
#       cache_key="user",
#       clazz=PrivateUserModel,  # 查的那张表
#       clazz_attr=PrivateUserModel.username,  # 查的是那个字段
#     )
#     result = await asyncio.gather(
#       asyncio.create_task(_user_cache.get_cache("zhangsan")),
#       asyncio.create_task(_user_cache.get_cache("zhangsan")),
#       asyncio.create_task(_user_cache.get_cache("zhangsan")),
#     )
#     print(result)
#
#
#   asyncio.run(main())
