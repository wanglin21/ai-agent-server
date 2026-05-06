import asyncio
import os
import time
from dataclasses import Field

from fastapi import FastAPI
from langchain.chat_models import init_chat_model
from langserve import add_routes
from pydantic import BaseModel, Field as PydanticField

from app.utils.llm_utils import create_llm


def add_test_route(app: FastAPI):
  @app.get("/chat")
  async def chat():
    model_qwen = create_llm(platform_code='bailian-qwen-turbo')
    model_qwen_output = model_qwen.invoke("你好，你是谁").content
    print(f"model_qwen output: {model_qwen_output}")

    model_doubao = create_llm(platform_code='huoshan-doubao')
    model_doubao_output = model_doubao.invoke("你好，你是谁").content
    print(f"model_doubao output: {model_doubao_output}")

    return {
      "model_qwen_output": model_qwen_output,
      "model_doubao_output": model_doubao_output
    }

  # Edit this to add the chain you want to add
  # add_routes(app, NotImplemented)

  model = init_chat_model(
    model="doubao-1-5-pro-32k-250115",  # 你的模型名
    model_provider="openai",  # 必须填 openai（兼容协议）
    base_url="https://ark.cn-beijing.volces.com/api/v3/",  # 你的自定义 API URL
    api_key="b1e7c7e0-33af-480e-b0a8-2812ba97f7b1",  # 本地模型随便填
    temperature=0.7,
    streaming=False
  )

  add_routes(app=app, runnable=model, path="/doubao")
  add_routes(app=app, runnable=create_llm("bailian-qwen-turbo"), path="/qwen-turbo")

  @app.get("/double")
  async def double(num: int):
    return { "result": num * 2 }

  @app.post("/items/create")
  async def read_item(record: ItemCreateSchema):
    return { "record": record }

  @app.get("/test")
  async def test():
    print(f"Process {os.getpid()} handling /test")
    return {"message": "Hello World"}

  @app.get("/sync_delay")
  async def sync_delay(delay: int = 1):
    """同步延迟delay秒"""
    print(f"Process {os.getpid()} handling /sync_delay")
    time.sleep(delay)
    return {"hello": "world"}

  @app.get("/async_delay")
  async def async_delay(delay: int = 1):
    """异步延迟delay秒"""
    print(f"Process {os.getpid()} handling /async_delay")
    await asyncio.sleep(delay)
    return {"hello": "world"}


class ItemCreateSchema(BaseModel):
    name: str = PydanticField(..., description="名称")
    age: int | None = PydanticField(default=None, description="年龄")


