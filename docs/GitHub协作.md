# HW-Yue/ticket 协作者指南

组员先读 [AGENTS.md](../AGENTS.md) 第二节。大家使用同一仓库、自己的账号和短期任务分支。组长的语音服务保持独立。

## 开通写权限

岳宏伟在仓库 Settings → Collaborators 中按 GitHub 用户名邀请组员。组员接受邀请后直接克隆 https://github.com/HW-Yue/ticket.git 。仓库已公开，任何人可读，只有获得写权限的组员可以推送任务分支。不得共享账号、SSH 私钥或访问令牌。

## 谁需要批准

| PR 发起人 | 人工审批 | 合并条件 |
|---|---|---|
| 组员 | @HW-Yue 对最新提交选择 Approve | 同步 main、检查通过、讨论解决 |
| @HW-Yue 本人 | 免人工审批 | 同步 main、检查通过、讨论解决 |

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
- 运行 unittest，包含领域规则、SQL 基类回滚和 OpenAPI 文档一致性。当前没有启动真实 MySQL、浏览器或外部语音服务，相关联调结果由提交人附在 PR。

普通成员从 [AGENTS.md 第二节](../AGENTS.md) 开始。每次发起 PR 会显示[评审模板](../.github/pull_request_template.md)。
