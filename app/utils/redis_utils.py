import uuid
from contextlib import asynccontextmanager
from typing import AsyncContextManager

import redis.asyncio as redis
from fastapi.logger import logger

from app.config.env import env


class RedisUtils:
  """Redis工具类"""

  def __init__(
    self,
    redis_host: str,
    redis_port: str,
    redis_password: str,
    redis_db: str,
  ):
    self.redis_pool = redis.ConnectionPool(
      host=redis_host,
      port=redis_port,
      password=redis_password,
      db=redis_db,
      encoding="utf-8",
      decode_responses=True,

      #/*@formatter:off*/
      health_check_interval=5,   # 每5s自动发送一个ping，保持连接激活状态
      socket_keepalive=True,     # 启动TCP层保活
      socket_connect_timeout=5,  # socket连接超时时间
      retry_on_timeout=True,     # 超时自动重试
      # /*@formatter:on*/
    )

  # 获取redis连接客户端，不需要手动释放连接；
  @asynccontextmanager
  async def get_redis_connection(self) -> AsyncContextManager[redis.Redis]:
    try:
      redis_client = redis.Redis(connection_pool=self.redis_pool)
      yield redis_client
    except Exception as e:
      logger.error(f"Redis connect error {e}")
      print(e)

  # 测试redis连接是否正常
  async def check_redis_connection(self):
    """检查redis连接"""
    async with self.get_redis_connection() as redis_client:
      try:
        ping_flag = await redis_client.ping()
        if not ping_flag:
          raise Exception("Redis ping error")
        random_id = str(uuid.uuid4())
        # 立马缓存一条数据
        await redis_client.set("__init_setup__", random_id, ex=30)
        cache_random_id = await redis_client.get("__init_setup__")
        if cache_random_id != random_id:
          raise Exception("Redis init error, 读写一致性检查失败。")
        print("✅ Redis connection successful：", f"redis://{env.redis_password}@{env.redis_host}:{env.redis_port}/{env.redis_db}")
      except Exception as e:
        logger.error(f"Redis connect error {e}")
        raise e

  # 关闭redis连接池
  async def close_redis_connection(self):
    if self.redis_pool:
      await self.redis_pool.disconnect()
      print("✅ Redis connection closed")


# 全局单例的redis工具类
redis_utils = RedisUtils(
  redis_host=env.redis_host,
  redis_port=env.redis_port,
  redis_password=env.redis_password,
  redis_db=env.redis_db,
)
