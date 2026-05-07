import asyncio
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime

import redis

from app.utils.redis_utils import redis_utils


# 获取redis分布式锁
# 分布式锁：意思是多个不同服务器的后端，都可以互斥访问同一个资源
# 非分布式锁：只有一个后端实例中，能够实现多个请求互斥访问同一个资源
@asynccontextmanager
async def get_redis_lock(
  # /*@formatter:off*/
  lock_key: str,                  # 资源的名称
  redis_client: redis.Redis,      # redis连接
  timeout: int = 10,              # 锁的最大占用时间（相当于限制了任务的最大执行时间）
  acquire_timeout: int = 30,      # 获取锁的超时时间
  retry_interval: float = 0.1     # 获取锁的时间间隔
  # /*@formatter:on*/
):
  lock_token = str(uuid.uuid4())
  start_time = time.time()
  try:
    while True:
      acquired = await redis_client.set(lock_key, lock_token, nx=True, ex=timeout)
      if acquired:
        break
      if time.time() - start_time > acquire_timeout:
        # 锁的过期时间到了，没有拿到锁，抛出超时异常
        raise TimeoutError(f"锁的过期时间到了:{lock_token}")

      # 稍微等一下，避免空转 CPU
      # 等待，到下一次循环，再次尝试获取锁
      await asyncio.sleep(retry_interval)

    # 执行到这里说明拿到锁了
    yield lock_token
  finally:
    # 不论如何都要释放锁
    await redis_client.eval(RELEASE_LUA_SCRIPT, 1, lock_key, lock_token)


RELEASE_LUA_SCRIPT = """
-- KEYS[1] 是 lock_key
-- ARGV[1] 是我们持有的 lock_token (uuid)

-- 1. 取出当前 Redis 里存的 token
if redis.call("get", KEYS[1]) == ARGV[1] then
    -- 2. 如果值相等，说明这把锁还是我的，可以安全删除
    return redis.call("del", KEYS[1])
else
    -- 3. 如果值不相等，说明锁已经过期被别人占领了，我什么都不做
    return 0
end
"""

if __name__ == '__main__':
  # # 一个锁在缓存中最大占用时间
  # lock_timeout = 10
  # # 分布式锁获取的超时时间
  # acquire_timeout = 20
  #
  #
  # # 申请资源锁
  # # 如果成功返回，那么一定是拿到了锁；
  # # 只有一种情况拿不到锁，就是不停地循环，直到超时都没有拿到锁 -> 抛出超时异常
  # async def acquire_lock(lock_name: str, lock_token: str):
  #   async with redis_utils.get_redis_connection() as redis_client:
  #     # lock_name 是资源的名称，同时也是redis缓存的key
  #     # lock_token 是锁的标识（意思就是是谁的锁），同时也是redis缓存的值
  #     # nx=True，redis的行为就是，只有当这个 lock_name 缓存不存在的时候，才会设置这个值
  #     # 如果没有这个nx=True，意思相当于每个人都可以设置缓存 cache[lock_name]=lock_token
  #     # redis是单线程的。只能一个一个地处理数据写入动作，多个任务的写入请求必然会有一个先来后到的规则
  #     # ex=lock_timeout，一个锁占用资源的最大时间，就是这个缓存的过期时间；
  #     # acquire: bool = await redis_client.set(lock_name, lock_token, nx=True, ex=lock_timeout)
  #     # if acquire:
  #     #   return True
  #     # return False
  #
  #     start_time = time.time()
  #
  #     # 循环
  #     while True:
  #       # 获取锁
  #       acquire: bool = await redis_client.set(lock_name, lock_token, nx=True, ex=lock_timeout)
  #       if acquire:
  #         # 拿到了锁，退出循环
  #         break
  #       # 当前时间 - 开始时间 > 锁的超时时间   ==>> 说明获取锁超时了
  #       if time.time() - start_time > acquire_timeout:
  #         # 锁的过期时间到了，没有拿到锁，抛出超时异常
  #         raise TimeoutError(f"锁的过期时间到了:{lock_token}")
  #
  #       # 稍微等一下，避免空转 CPU
  #       # 等待，到下一次循环，再次尝试获取锁
  #       await asyncio.sleep(0.1)
  #
  #
  # # 释放资源锁
  # async def release_lock(lock_name: str, lock_token: str):
  #   async with redis_utils.get_redis_connection() as redis_client:
  #     # 直接 redis_client.delete 释放锁是有问题
  #     """
  #     模拟一个错误释放锁的场景
  #     1.  A 拿到锁的时间 2026-04-26 14:52:16
  #     2.  A 任务执行时间 11s；
  #     3.  在 A 任务结束，准备释放锁的这个时间 2026-04-26 14:52:27
  #     4.  在 “2026-04-26 14:52:27”因为超过了锁占用的最大时间(10s)，这时候，锁已经被其他任务占用
  #     5.  假设此时资源锁是被B占用了，此时 cache[lock_name] = 'B'
  #     6.  这个时候，如果A无脑地释放锁：delete cache[lock_name]，相当于A在释放锁的时候，把B的锁给释放了
  #     应该怎么做？ ==>> "如果这个锁的标识是我自己的，就释放，不是我自己的，就不释放"
  #     if lock_token == 'A'
  #       delete cache[lock_name]
  #     else:
  #       pass;
  #     不能先 redis_client.get() 得到值判断，然后再写；因为网络的原因；redis返回结果，程序拿到 redis_client.get() 的这个值的时候，值已经是旧的了，是脏数据
  #     我们需要一个原子操作，这个原子操作就是：“读取值，然后判断值，然后再释放锁”，原子操作就是中间不经过任何的网络传输，或者执行其他逻辑代码；
  #     """
  #     # await redis_client.delete(lock_name)
  #
  #     """
  #     lua 执行脚本中，有keys参数，有args参数；
  #     1：表示keys参数有多少个；这里是1，表示后面有1个参数，可以放到 keys 数组参数列表中
  #     剩下的参数，都会归类到 ARGV 数组参数列表中
  #     """
  #     await redis_client.eval(RELEASE_LUA_SCRIPT, 1, lock_name, lock_token)

  # 执行任务
  async def job(
    lock_name: str,  # 资源的名称
    lock_token: str,  # 任务标识
    job_duration: int,  # 任务的执行时长
  ):
    async with redis_utils.get_redis_connection() as redis_client:
      print(f"任务开始：{lock_name}", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
      async with get_redis_lock(lock_key=lock_name, redis_client=redis_client):
        print(f"{lock_token} 拿到了锁", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        # 执行耗时的任务
        await asyncio.sleep(job_duration)

      # 这一步锁已经被释放了
      print(f"{lock_token} 任务结束，释放锁", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))


  async def main():
    print("应用开始", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    await asyncio.gather(
      # 最多只能有一个资源在使用这个资源lock:张三，使用期间，其他任务等待；
      asyncio.create_task(job("lock:张三", "A", 1)),
      asyncio.create_task(job("lock:张三", "B", 2)),
      asyncio.create_task(job("lock:张三", "C", 3)),
    )
    print("应用结束", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))


  asyncio.run(main())
