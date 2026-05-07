import asyncio

from fastapi import FastAPI, HTTPException
from sqlalchemy import update
from sqlmodel import select
from starlette import status

from app.controller.add_concurrent_route import DemoRechargeBodyScheme
from app.model.LlmDemoModel import LlmDemoModel
from app.utils.mysql_utils import async_session
from app.utils.redis_lock import get_redis_lock
from app.utils.redis_utils import redis_utils


def add_concurrent_route_redis_lock(app: FastAPI):
  @app.post('/llm_demo/recharge/redis_lock')
  async def _recharge_redis_lock(body: DemoRechargeBodyScheme):

    # 重试次数越大，业务操作成功率越高，CPU压力，内存压力会变大
    # 越小，后端服务器压力小，但是业务处理失败概率会变大；
    max_retries = 3

    # 乐观锁：更新的时候做原子性操作：如果记录没有被被别人改过，那么我们就正常地更新；
    # 如果说更新的时候，记录被别人改过了，那么我们就重来（查询，处理业务逻辑，更新）；
    for i in range(max_retries):
      try:
        async with redis_utils.get_redis_connection() as redis_client:
          # redis 分布式锁，可以兼容多个后端实例的业务场景
          async with get_redis_lock(lock_key=f"lock:recharge:{body.id}", redis_client=redis_client):
            async with async_session() as session:
              async with session.begin():
                # 开启事务
                # /*---------------------------------------查询-------------------------------------------*/
                query = (select(LlmDemoModel).where(LlmDemoModel.id == body.id))
                result = await session.execute(query)
                obj: LlmDemoModel | None = result.scalars().first()

                if not obj:
                  raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="充值的记录不存在", )

                # 此时这条记录的版本号
                old_version = obj.version

                # ----------------------------------------处理业务逻辑-------------------------------------------*/
                # 中间处理业务逻辑，此时是耗时间的
                await asyncio.sleep(2)
                # 此时 obj 可能已经被修改了， obj.amount 已经是另一个值

                # 【记录被别人改过了】->我们需要有一个版本号字段，来判断记录有没有被别人改过

                # /*---------------------------------------更新-------------------------------------------*/
                statement = (
                  # 更新语句
                  update(LlmDemoModel).where(
                    LlmDemoModel.id == body.id,
                    # 这条数据必须是我查的时候的哪条数据，没有被别人改过
                    LlmDemoModel.version == old_version
                  ).values(
                    amount=obj.amount + body.amount,
                    version=obj.version + 1
                  )
                )
                update_result = await session.execute(statement)
                # obj.amount 值还是旧的，需要刷新
                await session.refresh(obj)

                if update_result.rowcount > 0:
                  # 更新成功
                  return {
                    "result": obj
                  }
                # 这里一定要抛异常，把“await session.execute(statement)”的变更给回滚
                raise Exception("充值的记录被别人修改了，请重新提交:" + str(body.amount))
      except Exception as e:
        if "被别人修改了" in str(e):
          if i == max_retries - 1:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="系统繁忙：" + str(e))
          # 重来（拿一份新的肯德基菜单，回去排队去想买哪一个套餐）
          print(f"{body.id} 重置 {body.amount} 重试第 {i + 1} 次")
          continue
        raise e
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="系统繁忙")
