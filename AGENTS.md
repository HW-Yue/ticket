# 机票预订系统开发约定

本仓库维护 FastAPI 业务后端和原版 `public/` 页面。语音助手 `ticket-agent` 独立部署，仅通过 HTTP 调用业务接口。

## 开工前

按任务书在自己的业务包内开发。跨域只引用公开协议和契约，公共文件变更先与岳宏伟协调。

- [邹翔 · 航班与库存](docs/team/aviation.md)
- [顾一诚 · 账号、档案与客服](docs/team/identity.md)
- [刘炎旭 · 查票、预订与出票](docs/team/sales.md)
- [胡海涛 · 退改签、财务与统计](docs/team/aftersales.md)
- [岳宏伟 · 语音助手、集成与评审](docs/team/agent.md)

## 必须遵守

1. 按 [DDD 开发规范](docs/开发规范.md) 分层。跨域走公开协议，交易共享事务，服务端校验权限和订单归属。
2. 保持[接口契约](docs/接口文档.md)与原页面兼容。未实现的交易不得返回成功。禁止提交密钥、真实旅客资料或本地数据库。
3. 接口变化后运行 `uv run --locked python -m tools.export_api`，同步任务书与生成文档。提交前运行 `bash tools/check.sh`。
4. 按[同仓库协作流程](docs/GitHub协作.md)从最新 `main` 拉分支、提 PR，禁止直推。组员的最新提交须由 @HW-Yue 批准。仅 @HW-Yue 发起的 PR 免人工审批，所有 PR 均须通过自动检查。
