# 机票预订系统 · 协作开发框架

Python 3.11+、FastAPI、原版三端静态页面。运行 `uv run python main.py` 或在 macOS 双击「启动.command」。已有虚拟环境也可以用 `.venv/bin/python main.py`。

[旅客端](http://127.0.0.1:8000/passenger/) · [旅行社](http://127.0.0.1:8000/agency/) · [航司后台](http://127.0.0.1:8000/admin/) · [Swagger](http://127.0.0.1:8000/docs)

先读 [AGENTS.md 分工和开发边界](AGENTS.md)，再查看 [接口手册](docs/接口文档.md)、[联调指南](docs/联调指南.md) 和 [OpenAPI JSON](docs/openapi.json)。

当前为教学框架。旅客选择演示航班，确认预订后在订单页点击“模拟付定金”，立即生成取票通知与账单。航司核验取票后模拟结清尾款。订单保存在单进程内存，重启清空，不扣真实资金、不占用库存。仅使用虚构资料。其余未实现接口返回 501。

## 开发命令

- 测试用 `uv run python -m unittest discover -v`。
- 导出文档用 `uv run python -m tools.export_api`。接口定义和状态来自路由，生成文件不要手改。
- 启动预览无需 MySQL。需要持久化时在本地 .env 配置 DB_PASSWORD、DB_PORT（默认 3307），确认已有 compose.yaml 指定的镜像后运行 `docker compose up -d --wait`。原有数据卷可能包含旧数据。开发迁移和破坏性测试使用独立数据库，服务不会自动建表。

入口为 `app/main.py`。以 `GET /api/v1/flights` 为例，路由经航空域 deps 注入内存仓储，调用应用层 flights.list_flights，使用领域对象和协议，再按 FlightView 输出。SQL 仓储与跨域协议等待成员实现。

协作开发请先阅读 [DDD 开发规范](docs/开发规范.md) 和 [同仓库协作与主分支保护](docs/GitHub协作.md)。提交前执行 `bash tools/check.sh`。
