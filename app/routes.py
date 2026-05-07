from app.controller.add_auth_route import add_auth_route
from app.controller.add_complex_search_route import add_complex_search_route
from app.controller.add_concurrent_route import add_concurrent_route
from app.controller.add_concurrent_route_optimistic import add_concurrent_route_optimistic
from app.controller.add_concurrent_route_redis_lock import add_concurrent_route_redis_lock
from app.controller.add_custom_stream_route import add_custom_stream_route
from app.controller.add_docs_route import add_docs_route
from app.controller.add_file_route import add_file_route
from app.controller.add_graph_proxy_route import add_graph_proxy_route
from app.controller.add_test_route import add_test_route
from app.model.LlmDemoModel import LlmDemoModel
from app.model.ResumeTemplateModel import ResumeTemplateModel
from app.model.ResumeTemplateVueModel import ResumeTemplateVueModel
from app.model.ResumeUserModel import ResumeUserModel
from app.model.ResumeUserVueModel import ResumeUserVueModel
from app.utils.add_model_routes import add_model_routes
from app.utils.add_proxy_routes import add_proxy_routes
from app.utils.next_id import add_next_id_route

# /*@formatter:off*/
routes = [
  add_docs_route,               # 代理文档静态资源
  add_test_route,               # 测试接口
  add_graph_proxy_route,        # 代理自定义工作流
  add_custom_stream_route,      # 自定义流式接口
  add_complex_search_route,     # 多条件组合查询示例
  add_next_id_route,            # 生成ID接口
  add_file_route,               # 文件上传接口
  add_auth_route,               # 用户登录注册认证
  add_concurrent_route,         # 并发接口示例
  add_concurrent_route_optimistic, # 乐观锁接口示例
  add_concurrent_route_redis_lock, # 乐观锁+分布式锁接口示例

  lambda app: add_proxy_routes(app, 'huoshan-doubao'),
  lambda app: add_proxy_routes(app, 'huoshan-doubao-vision'),
  lambda app: add_proxy_routes(app, 'bailian-qwen3.6-plus'),

  lambda app: add_model_routes(app, clazz=LlmDemoModel, route_prefix="/llm_demo"),                        # 增删改查示例实体类
  lambda app: add_model_routes(app, clazz=ResumeTemplateModel, route_prefix="/llm_resume_template"),      # 简历模板实体类
  lambda app: add_model_routes(app, clazz=ResumeUserModel, route_prefix="/llm_resume_user"),              # 用户简历实体类
  lambda app: add_model_routes(app, clazz=ResumeTemplateVueModel, route_prefix='/llm_resume_template_vue'),# 简历模板
  lambda app: add_model_routes(app, clazz=ResumeUserVueModel, route_prefix='/llm_resume_user_vue'),      # 用户简历
]
# /*@formatter:on*/
