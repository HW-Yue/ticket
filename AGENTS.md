# 机票预订系统团队开发约定

这是四个业务域共用的 FastAPI 后端，原三端页面位于 `public/`。岳宏伟在独立的 ticket-agent 服务中接入豆包语音识别和后台 Agent。本仓库只提供业务 HTTP 接口，不存放语音密钥，也不依赖 Agent 进程。

## 开发入口

首次发布框架后，所有修改都从最新 `main` 新建短期分支，必须提交 Pull Request，由岳宏伟（@HW-Yue）本人批准最新提交并通过自动检查后才能合并。每次提交前在仓库根目录运行 `bash tools/check.sh`。下文第六节给出完整流程，[GitHub 初始化指南](docs/GitHub协作.md) 供仓库管理员使用。

## 一、按业务域认领代码

以下为确认后的五人分工。现有目录和接口手册仍按原代码位置分组，领取任务以本表为准。每位成员使用自己的账号和分支。

| 负责人 | 主目录 | 建议分支 | 职责 |
|---|---|---|---|
| 邹翔 | `aviation` | `feat/aviation-flight-search` | 航空资源、航班管理、排班调度、库存 |
| 顾一诚 | `identity` | `feat/identity-store-scope` | 用户权限、组织门店、档案、消息、公告、客服工单 |
| 刘炎旭 | `sales` | `feat/sales-deposit` | 查票推荐、中转、预订、支付、出票、乘机 |
| 胡海涛 | `aftersales` | `feat/aftersales-refund` | 订单撤销、停航、退改签、财务和运营分析 |
| 岳宏伟 | 独立 `ticket-agent` | `feat/agent-voice-input` | 语音助手、架构设计、系统集成与联调 |

**现有代码中的跨目录分工**（同时适用于 API 层和应用层）

- 顾一诚接手 `aftersales/support.py`、`aftersales/announcements.py` 以及对应的消息、公告与工单模型和仓储。
- 刘炎旭接手 `aviation/planning.py` 和 `aviation/dispatch.py` 的 transfers。航班列表及详情由邹翔提供基础数据，刘炎旭负责面向旅客的筛选和推荐。
- 胡海涛接手 `sales/orders.py` 的 cancel 用例，调用刘炎旭提供的订单状态接口和邹翔提供的库存接口。其他订单用例仍归刘炎旭。

每位成员在以下路径中将 `<域>` 换成自己的目录名。以邹翔的查航班为例，入口为 `app/api/v1/aviation/flights.py`，用例为 `app/application/aviation/flights.py`，领域对象和仓储协议在 `app/domain/aviation/`，内存实现为 `app/repositories/aviation/memory.py`。

| 路径 | 在这里写什么 |
|---|---|
| `app/api/v1/<域>/` | FastAPI 路由、账号依赖、参数和输出模型。新路由在本域 __init__.py 中注册 |
| `app/application/<域>/` | 同名用例文件，编排校验、仓储、事务与跨域调用。ports.py 定义供其他域使用的能力 |
| `app/domain/<域>/models.py` | 聚合、值对象、状态转换及不变量。可以按聚合继续拆文件 |
| `app/domain/<域>/repository.py` | 由领域定义的仓储协议，只描述操作及语义 |
| `app/repositories/<域>/` | memory.py 用于联调，正式实现新增 mysql.py 或按聚合拆分的 SQL 适配器 |
| `migrations/<域>/` | 本域独占的建表和迁移脚本，按 001、002 编号，注明执行顺序。当前没有自动迁移 |
| `tests/<域>/` | 本域单测、接口测试、失败回滚和越权测试 |

## 二、每个人的具体边界

### 邹翔 · 航班运营

- 负责机场、机队、航线模板、班次、执飞安排、维修排期和机场进出港。管理班次容量和余座。航班取消后的旅客处置由胡海涛协调。
- 定义和实现 `aviation/ports.py` 中的 Inventory，供交易和售后在同一事务中使用。多班次按主键升序锁定，保证可售、锁定、已售之和等于容量。
- 当前 `aviation/deps.py` 的 seed 是预览依赖。接入持久化时替换注入点，同时移除 preview.py 中固定的可售状态和演示报价。
- 主要契约在 `app/schemas/flights.py`、`operations.py`、`planning.py` 的航班相关类型。对照前端 flights.js、flightForms.js、routes.js。
- 验收同号跨日独立、余座不足、调价后的旧报价拒绝、排班冲突整批回滚、20 个请求争抢最后一座。

### 顾一诚 · 用户与旅行社

- 负责注册、登录、注销、用户资料、机构管理员账号、组织归属与数据权限管理、消息通知、公告、客服工单、档案增删改查、历史旅客导入及客户汇总。替换演示口令，保留登录响应的 account、role、token 字段。
- 保留普通旅客。机构端统一使用管理员角色，按所属机构区分旅行社管理员和航空公司管理员。旅行社管理员只管理本门店的旅客及代订业务。航空公司管理员统一负责航班、出票、乘机登记、旅客清单和全局运营财务。
- 负责 `app/api/deps.py`、`app/schemas/forms.py` 与 `passengers.py`。提供 ProfileAccess，供建单使用。档案修改不能覆盖旧订单快照。
- 对照 core.js、passengers.js 和 booking.js。验收跨门店读取和修改均失败、注销后旧令牌失效、旅客不可猜测档案编号。输出和日志不能泄露证件全文或令牌。

### 刘炎旭 · 交易票务

- 负责航班查询筛选、最低票价日历、智能推荐、中转方案、预订、订单详情、支付定金、柜台出票、选座、模拟登机牌和乘机登记。登机牌归 sales，机场动态归 aviation。
- 负责订单状态和订单事件的唯一写入口 OrderOperations。以账号和 request_id 保证建单幂等。复用身份域的档案、航班域的库存和售后域的记账能力。
- 主要契约在 `app/schemas/orders.py`、`boarding.py` 和 `operations.py` 的选座类型。对照 booking.js、orders.js。
- 验收重复请求只扣一次库存，定金按整元向上取 20%，错误凭证不收款，取票截止瞬间拒绝出票，同一座位只能分配一次。

### 胡海涛 · 售后与运营

- 负责订单撤销、停航安置、逾期扫描、退改签和差价计算、退款待办、流水对账、运营统计及客座率分析。定时任务入口置于 `app/tasks/aftersales/`，重复扫描不得重复释放。
- 提供 Accounting。流水追加写，按原单关联追踪结转。退款与免费换班互斥。订单状态和库存变动分别走 OrderOperations 与 Inventory。
- 主要契约在 `app/schemas/analytics.py`。对照 orders.js、ledger.js、reports.js。
- 验收改签失败保留原票；停航换班不涨价；反向并发改签账实一致；取消班次排除在客座率外；退款金额不超过实收。

### 岳宏伟 · 智能语音助手与系统集成

- 独立开发语音助手前端和 WebSocket 交互。豆包仅负责 ASR 语音转文字，后台 Agent 负责语义理解和业务操作。
- 负责 LLM 接入、Agent Loop、工具注册与执行、提示词、多轮记忆、交易二次确认、整体架构与跨服务联调。

## 三、协作和事务规则

1. 先读 [接口文档](docs/接口文档.md) 和 [联调指南](docs/联调指南.md)。按同名文件从 API 找到应用用例。替换 PendingUseCase 或预览返回值，保留旧页面使用的路径、方法、参数和响应外形。
2. 领域层只依赖标准库和本项目领域类型。接口层不写 SQL。应用用例通过注入取得仓储协议，参考 aviation 的 FlightStore。共享响应类型在 `app/schemas/responses.py`，跨域修改先与调用方确认。
3. 跨域调用只依赖提供方的公开协议。禁止在自己的仓储直接修改他域表。订单归属必须在服务端检查，不能只依赖按钮可见性。需要数据库时由最外层用例使用 `app.repositories.transaction.transaction()`，将同一 Connection 传入各 SQL 仓储。禁止各自提交。
4. 约定先按编号升序锁班次，再锁订单，锁后重验权限、状态、报价及截止时间。有异常整笔回滚。支付、扣座和退款的成功不能用空响应模拟。
5. 原前端 `public/` 直接复用。不得为绕开后端契约修改页面、写死成功或替换为新前端。新增接口不一定有页面，先通过 Swagger 联调。
6. `app/main.py`、共享依赖、全局路由和导出工具由岳宏伟协调集成。Agent 走 HTTP 并透传用户身份，不读取业务库。下单、支付、退款和改签必须在明确确认后执行。
7. 从共同基线创建自己的分支，聚焦本域提交并通过合并请求集成。分支名是建议，本框架未替任何成员创建提交。不要提交 .env、密钥、本地数据库或 IDE 配置。

## 四、提交前检查

- 运行 `uv run python -m unittest discover -v`。每个写操作至少有成功、非法输入、无权限和冲突回滚用例。并发测试使用独立测试库。
- 接口可用后更新路由的 x-stage 并移除对应的 501 声明。运行 `uv run python -m tools.export_api`，同步提交 docs/openapi.json 和 docs/接口文档.md，再跑文档一致性测试。
- 记录本次验证的页面、接口、测试命令和未覆盖场景。需求文档使用 AI 时，保存实际提示词与简要人工修订记录，供课程附件使用。

## 五、仓储实现示例

- 从 `app/domain/<域>/repository.py` 选取对应协议。聚合使用不可变 dataclass，第一次保存 revision 为 0。更新时传入上次读取的版本，使用 save 返回的新实体继续操作。
- 参考 `tests/test_sql_repository.py` 的 ProfileRows，在 `app/repositories/<域>/mysql.py` 中继承 `SqlRepository[聚合类型]`。给出 SQLAlchemy Table、encode 写字段白名单和 decode 行映射，实现协议中的专用查询。通用基类适用于调用方提供 id 且带 revision 的单表。流水和事件仅允许追加，使用独立实现。
- `get(key, lock=True)` 在当前连接内请求行锁。MySQL 并发、唯一约束和事务隔离需要专门的集成测试。SQLite 内存测试仅用于验证 SQL 基类的映射和回滚。

## 六、从开发分支到合并

### 1. 开始一个任务

- 一项可独立验收的改动对应一个分支和一个 PR。先确认负责人、影响的接口和验收条件，避免多人同时重写同一模块。不要把个人分支当作长期主线。
- 分支名采用 `类型/业务域-任务`，例如 `feat/sales-deposit`、`fix/aviation-seat-count`、`test/identity-store-scope`。推荐小写英文和短横线。类型可选 feat、fix、test、refactor、docs、chore、ci。
- 检查工作区。如果有未提交改动，先处理自己的工作，不要用 reset、清理或强推覆盖队友的修改。

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c feat/sales-deposit
```

使用 Fork 时，按 [GitHub 协作指南](docs/GitHub协作.md) 配置 upstream，拉取和同步主线时使用 upstream/main，推送到自己的 origin。

### 2. 编写与验证

- API 参数和返回值都要有类型。领域模型维护业务约束，应用层编排权限与事务，仓储层参数化查询，禁止拼接用户输入。避免无关重构和全仓格式化。
- 金额沿用整数元，日期时间按联调指南解释。写接口在服务端验证角色、归属、状态以及幂等条件。禁止在日志和测试夹具中出现真实旅客资料、令牌或口令。
- 新增依赖用 `uv add` 并提交 pyproject.toml 和 uv.lock。变更接口时同步运行 `uv run --locked python -m tools.export_api`。不得通过跳过测试、删除断言或放宽权限绕过失败。
- PR 前检查索引。下例仅列出本次定金功能可能涉及的文件，按实际改动增减。门禁检查索引中的敏感文件名，仍需人工检查 diff 中的敏感内容。

```bash
git add app/api/v1/sales/payments.py app/application/sales/payments.py tests/sales
git diff --cached --check
git diff --cached
bash tools/check.sh
git commit -m "feat(sales): 校验定金支付状态并防止重复入账"
git push -u origin HEAD
```

提交标题和 PR 标题使用 `类型(业务域): 具体变化`。每个提交说明一个行为或修复及其原因，使用本人的 Git 身份。不要把分工或时间表写成完成记录。

### 3. 提交和评审 PR

1. 在 GitHub 选择 base 为 `main`，compare 为本次分支。按模板填写变更目的、关联需求、影响范围、复现步骤、验证结果及未测风险。尚未完成时使用 Draft。
2. 所有 PR 必须请岳宏伟（@HW-Yue）本人评审，在 GitHub 选择 Approve。其他成员的批准不能替代组长批准。跨域修改可额外邀请调用方复核。GitHub 不支持批准自己的 PR。岳宏伟在本仓库的变更由另一位成员独立复核并从其集成分支发起 PR，保留原提交作者，由岳宏伟审批。
3. 评审重点是越权、重复操作、并发回滚、接口兼容及迁移风险。需要修改时在原分支追加提交，回复评论并请求重新评审。不得自行批准自己的 PR。
4. 主线更新后，在任务分支执行 `git fetch origin` 和 `git merge origin/main`，解决冲突后重新运行检查再推送。不要强推共享分支。

### 4. 合并和收尾

- 启用仓库规则后，要求分支与主线同步、`ticket-ci` 通过、岳宏伟本人批准最新提交、评审讨论已解决。新增修改后重新取得批准。
- 由岳宏伟确认最新提交已获本人批准后使用 **Create a merge commit** 合并，保留任务分支的提交关系。禁止直接推送、强推或删除 main。合并后可删除已合并的远程任务分支。
- 本地执行 `git switch main`、`git pull --ff-only origin main`、`git branch -d feat/sales-deposit`。后续任务重新拉分支。已合并变更需要回退时，使用 Revert PR，按相同流程评审。

本仓库为公开仓库。有写权限的成员推送任务分支，其他成员从自己的 Fork 发起 PR。owner-review 检查不通过时不得合并，即使网页允许点击合并按钮。自动检查和 GitHub 强制规则的范围见 [GitHub 协作指南](docs/GitHub协作.md)。
