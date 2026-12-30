# 顾一诚｜用户权限、旅客档案与客户服务

[团队分工](../../AGENTS.md) · [协作流程](../GitHub协作.md) · [接口字段](../接口文档.md) · [身份领域](../../app/domain/identity/) · [用例目录](../../app/application/identity/)

**首个 PR 建议用 `feat/identity-store-scope`。** 先让两个门店账号分别维护自己的旅客档案，证明从列表和单条 ID 两条路径都无法跨店访问。

本域的[请求和响应模型](../../app/schemas/identity/)独立维护。单独运行 `uv run --locked python -m unittest discover -s tests/identity -t .`。

## 开发顺序

1. 对照 [身份依赖](../../app/api/deps.py) 和 [账号模型](../../app/domain/identity/models.py) 实现登录、退出、过期和账号停用。普通旅客自助操作，机构统一使用管理员角色，依机构区分旅行社管理员和航空公司管理员。门店身份由服务端解析。补充注册、用户资料和机构维护前先约定新增接口，注册请求不得自行授予管理权限。
2. 完成 passengers、customers 用例和 [ProfileAccess](../../app/application/identity/ports.py)。提供本店档案查询、修改、删除、历史订单导入及代订所需的旅客快照。档案更新不能覆盖已建订单。保留登录响应的 account、role、token。
3. 接手 [公告](../../app/application/identity/announcements.py) 和 [消息与客服工单](../../app/application/identity/support.py)。按受众过滤公告，按账号记录已读。工单仅允许发起人及授权航司人员查看，检查回复、解决、重开、结单和版本冲突。

## 协作边界

- 主目录为 [identity 路由](../../app/api/v1/identity/)、[仓储](../../app/repositories/identity/) 和 `migrations/identity/`。公告、消息、工单的模型和仓储均在 identity 内。
- 与刘炎旭确认订单归属字段和事件来源，与胡海涛确认取消、逾期、退款通知。通知只消费已确认的业务结果。不得用消息接口修改订单。
- 对照 [登录逻辑](../../public/js/core.js)、[档案页面](../../public/js/passengers.js) 和 [公告页面](../../public/js/announcements.js)。正式认证替换演示口令时与岳宏伟协调页面及 Agent 联调，不把正式密码写进前端。

## 验收

在 [tests/identity](../../tests/identity/) 覆盖门店和身份测试，跨域工单测试在 PR 中标明。

- agency 创建档案后 agency2 不能按 ID 读取或修改。旅客不能使用门店档案代订。
- 注销后的令牌返回 401，旅行社管理员访问航司财务返回 403。响应和日志不含完整证件号。
- 草稿对旅客不可见。一个账号读过消息不影响其他账号。过期版本的工单回复不能覆盖新内容。

## 认领接口清单

以下路径省略 `/api/v1`。最后一列相对于 `app/api/v1/` 和 `app/application/`。清单用于分工，接口当前状态以[手册](../接口文档.md)为准。

| 请求 | 工作内容 | 路由与用例 |
|---|---|---|
| `DELETE /announcements/{key}` | 删除公告 | `identity/announcements.py` |
| `DELETE /profiles/{key}` | 删除档案并保留订单快照 | `identity/passengers.py` |
| `GET /agency/customers` | 按本店旅客档案汇总当前行程及退款余额 | `identity/customers.py` |
| `GET /announcements/{key}` | 查看公告详情 | `identity/announcements.py` |
| `GET /announcements` | 按账号角色查看公告 | `identity/announcements.py` |
| `GET /cases/overview` | 统计各类工单的待办量及最早等待时间 | `identity/support.py` |
| `GET /cases/{key}` | 查看工单与完整沟通记录 | `identity/support.py` |
| `GET /cases` | 按订单、主题、优先级和办理状态查询工单 | `identity/support.py` |
| `GET /messages` | 按订单状态和已读情况翻阅消息 | `identity/support.py` |
| `GET /passengers` | 查询本店最近经办的旅客 | `identity/passengers.py` |
| `GET /profiles/{key}` | 查看旅客档案 | `identity/passengers.py` |
| `GET /profiles` | 按姓名、单位或证件尾号搜索本店档案 | `identity/passengers.py` |
| `POST /announcements` | 创建公告或草稿 | `identity/announcements.py` |
| `POST /auth/login` | 登录演示账号 | `identity/auth.py` |
| `POST /auth/logout` | 注销当前会话 | `identity/auth.py` |
| `POST /cases/{key}/close` | 发起人确认结果或主动结单 | `identity/support.py` |
| `POST /cases/{key}/reopen` | 发起人说明原因，重新提交处理 | `identity/support.py` |
| `POST /cases/{key}/reply` | 追加问题或回复，转交另一方处理 | `identity/support.py` |
| `POST /cases/{key}/resolve` | 航司提交处理结果，等待发起人确认 | `identity/support.py` |
| `POST /cases` | 旅客或经办门店为订单发起咨询 | `identity/support.py` |
| `POST /messages/read` | 按消息编号批量标记已读 | `identity/support.py` |
| `POST /messages/{key}/read` | 确认单条消息，不影响其他账号 | `identity/support.py` |
| `POST /profiles/from-order/{key}` | 将本店历史旅客存入档案 | `identity/passengers.py` |
| `POST /profiles` | 新建旅客档案 | `identity/passengers.py` |
| `PUT /announcements/{key}` | 修改内容、接收对象或发布状态 | `identity/announcements.py` |
| `PUT /cases/{key}/priority` | 航司调整处理优先级 | `identity/support.py` |
| `PUT /profiles/{key}` | 更新旅客档案，省略证件号时保留原证件 | `identity/passengers.py` |
