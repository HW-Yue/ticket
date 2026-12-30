# 机票预订系统团队开发约定

这是四个业务域共用的 FastAPI 后端，原三端页面位于 `public/`。岳宏伟在独立的 ticket-agent 服务中接入豆包语音识别和后台 Agent。本仓库只提供业务 HTTP 接口，不存放语音密钥，也不依赖 Agent 进程。

## 一、协作者从这里开始

全组直接在 [HW-Yue/ticket](https://github.com/HW-Yue/ticket) 开发。每位组员使用自己的 GitHub 账号，接受协作者邀请后，将任务分支推到同一仓库。**任何人都不能直接推送 main。**

| 负责人和个人任务书 | 负责业务 | 首个分支示例 |
|---|---|---|
| [邹翔](docs/team/aviation.md) | 航空资源、排班、执飞和座位库存 | `feat/aviation-flight-store` |
| [顾一诚](docs/team/identity.md) | 账号权限、门店档案、消息、公告、工单 | `feat/identity-store-scope` |
| [刘炎旭](docs/team/sales.md) | 查票推荐、中转、预订、定金、出票和乘机 | `feat/sales-flight-search` |
| [胡海涛](docs/team/aftersales.md) | 订单撤销、停航、退改签、流水和统计 | `feat/aftersales-ledger` |
| [岳宏伟](docs/team/agent.md) | 独立语音 Agent、系统集成和 PR 评审 | `feat/agent-voice-input`（独立服务） |

**先读自己的任务书，再按[接口手册](docs/接口文档.md)核对字段。** 接口手册按代码目录分组。实际负责人以任务书为准，尤其注意航空域的查票、售后域的客服和交易域的撤销。

## 二、同仓库开发流程

### 1. 接受邀请，克隆一次

准备 Git、uv、Python 3.13 和 Node.js 22。首次执行以下命令。已经克隆过的同学只需核对 `origin` 指向 `HW-Yue/ticket`，HTTPS 与 SSH 均可。能克隆公开仓库不代表有写权限，推送被拒时先确认邀请和本机登录账号。

```bash
git clone https://github.com/HW-Yue/ticket.git
cd ticket
git remote -v
uv sync --locked
uv run --locked python main.py
```

访问 [Swagger](http://127.0.0.1:8000/docs) 查看接口。调试账号见[联调指南](docs/联调指南.md)。在另一个终端执行后续 Git 命令。

### 2. 从最新 main 创建短期任务分支

一项可独立验收的改动对应一个分支和一个 PR。先确认负责人、接口和验收条件；同文件跨域修改提前约定函数边界。有未提交的工作先保存，不要覆盖。以下以刘炎旭开发定金为例。

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c feat/sales-deposit
```

分支格式为 `类型/业务域-任务`，使用小写英文和短横线。可用类型包括 feat、fix、test、refactor、docs、chore、ci。

### 3. 本地检查、提交和推送

变更 API 时先按第四节导出契约，并将实际修改的路由、模型、测试和文档一起暂存。下例只列定金用例涉及的部分路径。

```bash
git add app/api/v1/sales/payments.py app/application/sales/payments.py tests/sales
git diff --cached --check
git diff --cached
bash tools/check.sh
git commit -m "feat(sales): 校验定金支付状态并防止重复入账"
git push -u origin HEAD
```

提交和 PR 标题用 `类型(业务域): 具体变化`。使用本人身份，避免混合无关改动。文件名检查无法识别源码内的密钥，提交前人工检查差异。

### 4. 发起 PR 并处理评审

1. 进入 [New pull request](https://github.com/HW-Yue/ticket/compare)，两侧均选 `HW-Yue/ticket`，base 选 `main`，compare 选自己的任务分支。按[模板](.github/pull_request_template.md)填写需求、影响范围、验证结果、未测风险和回退方案。未完成时使用 Draft。
2. **组员发起的 PR 必须由岳宏伟（@HW-Yue）本人批准最新提交。岳宏伟本人发起的 PR 免人工审批。** 判断依据为 GitHub PR 发起账号。不要让组长代开组员的 PR。所有 PR 都要通过 `ticket-ci`、`owner-review`，同步主线并解决评审讨论。
3. 组员看到 `owner-review` 提示等待批准时，请邀请 @HW-Yue。按意见在原分支追加提交并推送，逐条回复后重新申请批准。其他同学可以参与评审，不能替代组长。
4. 主线更新后，在任务分支执行 `git fetch origin` 和 `git merge origin/main`。解决冲突、重新检查、推送，再请求评审。不要强推共享分支。

### 5. 合并与清理

岳宏伟核对检查结果及讨论后选择 **Create a merge commit**。合并后可删除远程任务分支。本地执行以下命令，下一项任务重新分支。已合并的修改需要回退时提交 Revert PR。

```bash
git switch main
git pull --ff-only origin main
git branch -d feat/sales-deposit
git fetch --prune origin
```

仓库权限和检查失败的处理方法见 [GitHub 协作指南](docs/GitHub协作.md)。

## 三、DDD 目录与跨域规则

| 路径 | 在这里写什么 |
|---|---|
| `app/api/v1/<域>/` | FastAPI 路由、账号依赖、参数和输出模型。新路由在本域 __init__.py 中注册 |
| `app/application/<域>/` | 同名用例文件，编排校验、仓储、事务与跨域调用。ports.py 定义供其他域使用的能力 |
| `app/domain/<域>/models.py` | 聚合、值对象、状态转换及不变量。可以按聚合继续拆文件 |
| `app/domain/<域>/repository.py` | 由领域定义的仓储协议，只描述操作及语义 |
| `app/repositories/<域>/` | memory.py 用于联调，正式实现新增 mysql.py 或按聚合拆分的 SQL 适配器 |
| `migrations/<域>/` | 本域独占的建表和迁移脚本，按 001、002 编号，注明执行顺序。当前没有自动迁移 |
| `tests/<域>/` | 本域单测、接口测试、失败回滚和越权测试 |

1. 先读 [接口文档](docs/接口文档.md) 和 [联调指南](docs/联调指南.md)。按同名文件从 API 找到应用用例。替换 PendingUseCase 或预览返回值，保留旧页面使用的路径、方法、参数和响应外形。
2. 领域层只依赖标准库和本项目领域类型。接口层不写 SQL。应用用例通过注入取得仓储协议，参考 aviation 的 FlightStore。共享响应类型在 `app/schemas/responses.py`，跨域修改先与调用方确认。
3. 跨域调用只依赖提供方的公开协议。禁止在自己的仓储直接修改他域表。订单归属必须在服务端检查，不能只依赖按钮可见性。需要数据库时由最外层用例使用 `app.repositories.transaction.transaction()`，将同一 Connection 传入各 SQL 仓储。禁止各自提交。
4. 约定先按编号升序锁班次，再锁订单，锁后重验权限、状态、报价及截止时间。有异常整笔回滚。支付、扣座和退款的成功不能用空响应模拟。
5. 原前端 `public/` 直接复用。不得为绕开后端契约修改页面、写死成功或替换为新前端。新增接口不一定有页面，先通过 Swagger 联调。
6. `app/main.py`、共享依赖、全局路由和导出工具由岳宏伟协调集成。Agent 走 HTTP 并透传用户身份，不读取业务库。下单、支付、退款和改签必须在明确确认后执行。
7. 路由参数和返回值应标注类型，SQL 使用参数绑定。金额使用整数元，时间按北京时间解释。禁止提交 .env、令牌、真实旅客资料、本地数据库和 IDE 配置。新增依赖用 `uv add` 并同步提交锁文件。

## 四、提交前检查

- 运行 `uv run python -m unittest discover -v`。每个写操作至少有成功、非法输入、无权限和冲突回滚用例。并发测试使用独立测试库。
- 接口可用后更新路由的 x-stage 并移除对应的 501 声明。运行 `uv run python -m tools.export_api`，同步提交 docs/openapi.json 和 docs/接口文档.md，再跑文档一致性测试。
- 记录本次验证的页面、接口、测试命令和未覆盖场景。需求文档使用 AI 时，保存实际提示词与简要人工修订记录，供课程附件使用。

## 五、仓储实现示例

- 从 `app/domain/<域>/repository.py` 选取对应协议。聚合使用不可变 dataclass，第一次保存 revision 为 0。更新时传入上次读取的版本，使用 save 返回的新实体继续操作。
- 参考 `tests/test_sql_repository.py` 的 ProfileRows，在 `app/repositories/<域>/mysql.py` 中继承 `SqlRepository[聚合类型]`。给出 SQLAlchemy Table、encode 写字段白名单和 decode 行映射，实现协议中的专用查询。通用基类适用于调用方提供 id 且带 revision 的单表。流水和事件仅允许追加，使用独立实现。
- `get(key, lock=True)` 在当前连接内请求行锁。MySQL 并发、唯一约束和事务隔离需要专门的集成测试。SQLite 内存测试仅用于验证 SQL 基类的映射和回滚。
