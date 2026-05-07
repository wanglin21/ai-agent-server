import datetime

from fastapi import FastAPI


def add_time_middlewares(app: FastAPI):
  """
  添加中间件，用于记录请求处理时间
  """

  @app.middleware("http")
  async def add_process_time_header(request, call_next):
    """
    记录请求处理时间
    """
    start_time = datetime.datetime.now()
    print(request, call_next)
    response = await call_next(request)
    process_time = (datetime.datetime.now() - start_time).total_seconds()
    response.headers["X-Process-Time"] = str(process_time)
    return response
