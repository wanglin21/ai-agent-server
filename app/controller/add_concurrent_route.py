import asyncio

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import Field
from sqlalchemy import update
from sqlmodel import select
from starlette import status

from app.model.BasicModel import BasicModel
from app.model.LlmDemoModel import LlmDemoModel
from app.utils.model_utils import FormattedDecimal
from app.utils.mysql_utils import AsyncSessionDep


class DemoRechargeBodyScheme(BasicModel):
  id: str = Field(..., description="充值的记录的ID")
  amount: FormattedDecimal = Field(..., description="充值的金额")

def add_concurrent_route(app: FastAPI):

  @app.post('/llm_demo/recharge')
  async def _recharge(body: DemoRechargeBodyScheme, session: AsyncSessionDep):
    async with session.begin():  # 开启事务
      # 使用 FOR UPDATE 悲观锁
      # 第一个请求给这条数据加了锁之后，后续的请求在查询这条数据的时候，会被卡主等待；
      # 这个锁是数据库层面实现；
      # 查询数据库，一定是有个先来后到的顺序，所以说，第一个拿到锁之后，后续的查询这条数据的请求都会被数据库阻塞；
      query = (select(LlmDemoModel).where(LlmDemoModel.id == body.id)).with_for_update()
      result = await session.execute(query)
      obj: LlmDemoModel | None = result.scalars().first()

      if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="充值的记录不存在", )

      obj.amount = obj.amount + body.amount
      session.add(obj)

    return {"result": obj}

  @app.post('/llm_demo/recharge/atomic')
  async def _atomic(body: DemoRechargeBodyScheme, session: AsyncSessionDep):
    async with session.begin():
      # update llm_demo set amount = '210' where id = '001' ❌️
      # update llm_demo set amount = (amount + 10) where id = '001' ✅️ 原子更新

      # 简单业务：给用户账户充值，充多少，就是多少 amount=LlmDemoModel.amount + body.amount
      # 复杂业务：根据用户的会员卡登记判断，白金卡，每次充值送10块钱，黄金卡送5块钱 ....

      # 查用户的会员卡
      # memberCard = select(LlmMamberCardModel.id == body.id)
      # delta_amount = 10 if memberCard.level == '白金' else 5

      # 此时，用户可能又来了一条注销会员卡的请求：
      # 系统层面禁用会员卡的请求
      # 会有很多种情况会改变会员卡的信息

      # 根据会员卡，计算充值赠送的金额
      statement = (
        update(LlmDemoModel).where(LlmDemoModel.id == body.id)
        .values(amount=LlmDemoModel.amount + body.amount)
      )
      result = await session.execute(statement)
      if result.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="充值的记录不存在")

      query = (select(LlmDemoModel).where(LlmDemoModel.id == body.id))
      result = await session.execute(query)
      obj: LlmDemoModel | None = result.scalars().first()
      return {"result": obj}


if __name__ == '__main__':
  async def main():
    recharge_url = 'http://127.0.0.1:7005/llm_demo/recharge/redis_lock'
    async with httpx.AsyncClient(timeout=30.0) as http_client:
      results = await asyncio.gather(
        # 目前是 200，三个请求处理完，预期结果应该是260
        asyncio.create_task(http_client.post(recharge_url, json={'id': '001', 'amount': 10})),
        asyncio.create_task(http_client.post(recharge_url, json={'id': '001', 'amount': 20})),
        asyncio.create_task(http_client.post(recharge_url, json={'id': '001', 'amount': 30})),
        asyncio.create_task(http_client.post(recharge_url, json={'id': '002', 'amount': 40})),
        asyncio.create_task(http_client.post(recharge_url, json={'id': '002', 'amount': 50})),
      )
      for result in results:
        if result.status_code == 200:
          data = result.json()
          obj = LlmDemoModel.to_obj(result.json().get('result'))
          print(obj.full_name, obj.amount)
        else:
          print(result.status_code, result.json())


  asyncio.run(main())
