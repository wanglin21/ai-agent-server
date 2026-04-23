from langchain_core.messages import HumanMessage
from langserve import RemoteRunnable


def _run_demo_remote_runnable():
    remote_llm = RemoteRunnable("http://127.0.0.1:7004/doubao/")
    print(
      remote_llm.invoke({"messages": [HumanMessage(content="你是谁，你可以做什么")]})
    )


    remote_llm = RemoteRunnable("http://127.0.0.1:7004/qwen-turbo/")
    print(
      remote_llm.invoke({"messages": [HumanMessage(content="你是谁，你可以做什么")]})
    )

_run_demo_remote_runnable()
