"""
自定义 SSE (Server-Sent Events) 流式响应路由

SSE 是一种服务器向客户端推送实时数据的技术,常用于:
- AI 对话的流式输出(打字机效果)
- 实时通知推送
- 进度条更新

与 WebSocket 的区别:
- SSE 是单向通信(服务器→客户端)
- 基于 HTTP 协议,更简单
- 自动重连机制
"""

import json

from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import StreamingResponse


def add_custom_stream_route(app: FastAPI):
  """
  注册自定义流式响应路由到 FastAPI 应用
  
  Args:
    app: FastAPI 应用实例
  """

  @app.post('/custom_stream')
  async def custom_stream(request: Request):
    """
    SSE 流式响应接口
    
    当客户端访问 /custom_stream 时,服务器会逐条推送数据,
    而不是一次性返回所有结果
    
    客户端示例(JavaScript):
      const eventSource = new EventSource('/custom_stream');
      eventSource.onmessage = (event) => {
        console.log('收到数据:', JSON.parse(event.data));
      };
    """
    
    async def generator_function():
      """
      异步生成器函数:逐条产生 SSE 格式的数据
      
      SSE 数据格式规范:
      - 每行以 'data: ' 开头
      - 每条消息以 '\n\n' (双换行)结束
      - 数据内容通常是 JSON 字符串
      """
      # 第一条消息:英文问候
      yield f'data: {json.dumps({"msg":"Hello, World!"})}\n\n'
      
      # 第二条消息:中文(ensure_ascii=False 保证中文正常显示,而不是 Unicode 编码)
      yield f'data: {json.dumps({"msg":"我是豆包"}, ensure_ascii=False)}\n\n'
      
      # 第三条消息:中文
      yield f'data: {json.dumps({"msg":"我是千问"}, ensure_ascii=False)}\n\n'
    
    # 返回流式响应
    # media_type="text/event-stream" 是 SSE 协议的标准 MIME 类型
    # 告诉浏览器这是一个事件流,保持连接打开
    return StreamingResponse(generator_function(), media_type="text/event-stream")
