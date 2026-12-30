# HW-Yue/ticket 协作者指南

组员先读 [团队分工](../AGENTS.md)。大家使用同一仓库、自己的账号和短期任务分支。组长的语音服务保持独立。

## 开通写权限

岳宏伟在仓库 Settings → Collaborators 中按 GitHub 用户名邀请组员。组员接受邀请后直接克隆 https://github.com/HW-Yue/ticket.git 。仓库已公开，任何人可读，只有获得写权限的组员可以推送任务分支。不得共享账号、SSH 私钥或访问令牌。

## 同仓库开发流程

### 1. 首次克隆与启动

准备 Git、uv、Python 3.13 和 Node.js 22。首次执行以下命令。已经克隆过的同学只需核对 `origin` 指向 `HW-Yue/ticket`，HTTPS 与 SSH 均可。能克隆公开仓库不代表有写权限，推送被拒时先确认邀请和本机登录账号。

```bash
git clone https://github.com/HW-Yue/ticket.git
cd ticket
git remote -v
uv sync --locked
uv run --locked python main.py
```

访问 [Swagger](http://127.0.0.1:8000/docs) 查看接口。调试账号见[联调指南](联调指南.md)。在另一个终端执行后续 Git 命令。

### 2. 从最新 main 创建短期任务分支

一项可独立验收的改动对应一个分支和一个 PR。先确认负责人、接口和验收条件。同文件跨域修改提前约定函数边界。有未提交的工作先保存，不要覆盖。以下以刘炎旭开发定金为例。

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c feat/sales-deposit
```

分支格式为 `类型/业务域-任务`，使用小写英文和短横线。可用类型包括 feat、fix、test、refactor、docs、chore、ci。

### 3. 本地检查、提交和推送

变更 API 时先按[开发规范](开发规范.md)导出契约，并将实际修改的路由、模型、测试和文档一起暂存。下例只列定金用例涉及的部分路径。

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

1. 进入 [New pull request](https://github.com/HW-Yue/ticket/compare)，两侧均选 `HW-Yue/ticket`，base 选 `main`，compare 选自己的任务分支。按[模板](../.github/pull_request_template.md)填写需求、影响范围、验证结果、未测风险和回退方案。未完成时使用 Draft。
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

## 主分支保护

[主线规则](../.github/main-ruleset.json) 对所有人适用，限制直推、删除和强推，只允许 Merge Commit。[评审规则](../.github/review-ruleset.json) 要求 [CODEOWNERS](../.github/CODEOWNERS) 批准，给仓库所有者保留仅限 PR 的例外。GitHub 原生例外按操作人判断，[owner-review](../.github/workflows/review.yml) 另外按 PR 发起人检查，组长不能据此跳过组员的审批。两套规则分别在 GitHub Settings → Rules → Rulesets 管理。修改本地 JSON 不会自动更新远端。

## 常见阻塞

| 现象 | 处理方式 |
|---|---|
| 推送任务分支报 403 | 确认已接受邀请，`git remote -v` 指向本仓库，本机凭据属于自己的账号 |
| main 推送被拒 | 将当前提交保留在新分支，用 `git switch -c fix/域名-任务` 和 `git push -u origin HEAD` 后发起 PR |
| ticket-ci 失败 | 查看 Actions 的失败步骤，运行 `bash tools/check.sh` 复现，修复后推送原分支 |
| owner-review 等待批准 | 组员请求岳宏伟批准最新提交。新增推送后旧批准失效。组长本人发起的 PR 自动通过此项 |
| 分支落后或发生冲突 | 在任务分支合入 origin/main，和涉及的负责人核对差异，重新检查并推送 |

## 自动检查做什么

[CI 工作流](../.github/workflows/ci.yml) 在面向 main 的 PR、main 推送和手动运行时执行同一个 [本地脚本](../tools/check.sh)。运行环境只有只读仓库权限，无需配置项目密钥。

- uv 使用锁文件运行，依赖清单和锁文件不一致则失败。
- 检查 Git 索引中常见的环境文件、数据库、虚拟环境、私钥和 IDE 文件名。此项不扫描文件内容。
- Ruff 检查 Python 代码及格式，Node 检查 public 中的 JavaScript 模块语法。
- 运行 unittest，包含跨域导入限制、任务书与实际路由归属、领域规则、SQL 基类回滚和 OpenAPI 文档一致性。当前没有启动真实 MySQL、浏览器或外部语音服务，相关联调结果由提交人附在 PR。
