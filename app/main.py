import asyncio
import datetime
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Depends
from fastapi.openapi.docs import get_swagger_ui_oauth2_redirect_html, get_redoc_html, get_swagger_ui_html
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordBearer
from langchain.chat_models import init_chat_model
from langserve import add_routes
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.staticfiles import StaticFiles

from app.config.env import env
from app.controller.add_custom_stream_route import add_custom_stream_route
from app.controller.add_graph_proxy_route import add_graph_proxy_route
from app.routes import routes
from app.utils.get_local_ips import get_local_ips
from app.utils.llm_utils import create_llm
from app.utils.mysql_utils import check_database_connection
from app.middlewares.middleware import middlewares
from app.utils.redis_utils import redis_utils

"""
app/main.py 负责创建FastAPI的实例对象app
"""


@asynccontextmanager
async def lifespan(app: FastAPI):
  print(f"应用启动：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

  # FastAPI初始化前的检查动作
  result = await asyncio.gather(
    asyncio.create_task(check_database_connection()),
    asyncio.create_task(redis_utils.check_redis_connection()),
  )
  async_engine = result[0]

  # 是让FastAPI处理请求
  yield
  print(f"应用销毁：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

  # FastAPI退出程序
  await asyncio.gather(
    asyncio.create_task(async_engine.dispose()),
    asyncio.create_task(redis_utils.close_redis_connection()),
  )


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)


async def optional_oauth2(token: Optional[str] = Depends(oauth2_scheme)):
  return token


app = FastAPI(
  lifespan=lifespan,
  docs_url=None,  # 禁用默认 Swagger
  redoc_url=None,  # 禁用默认 ReDoc
  dependencies=[Depends(optional_oauth2)],
)

for add_route_func in routes:
  add_route_func(app)

for add_func in middlewares:
  add_func(app)

if env.server_enable_cors:
  app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
  )
