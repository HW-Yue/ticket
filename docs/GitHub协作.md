# GitHub 协作与合并门禁

仓库 [HW-Yue/ticket](https://github.com/HW-Yue/ticket) 使用 main 作为主分支。有写权限的组员使用自己的账号克隆仓库，再按 [AGENTS.md 第六节](../AGENTS.md) 开发。

**每个 PR 的最新提交必须由岳宏伟（@HW-Yue）本人批准。** 同学可补充评审，但不能替代组长。新增提交后需再次申请。组长本人不能批准自己发起的 PR，涉及其贡献时由另一位成员独立复核后发起集成 PR，保留真实提交作者。

[owner-review](../.github/workflows/review.yml) 只读查询 GitHub 评审记录，匹配最近一次有效决定和 PR 最新提交。尚未批准时显示失败是预期行为，提交评审后重新运行。合并前还须检查 PR 的最新评审记录并确认讨论已解决。主分支由规则集要求代码所有者批准，owner-review 作为补充提示。

## 组员通过 Fork 协作

尚未获得写权限的成员可以点击仓库右上角的 Fork。将下方 YOUR_LOGIN 换成自己的 GitHub 用户名。

```bash
git clone https://github.com/YOUR_LOGIN/ticket.git
cd ticket
git remote add upstream https://github.com/HW-Yue/ticket.git
git fetch upstream
git switch -c feat/sales-deposit upstream/main
```

按 AGENTS.md 完成修改和检查后，提交并执行 `git push -u origin HEAD`。在 GitHub 发起 PR，目标选择 `HW-Yue/ticket:main`，来源选择个人 Fork 中的任务分支。后续同步使用 `git fetch upstream` 和 `git merge upstream/main`。首次贡献的工作流可能需要维护者确认运行。

## 启用主分支保护

**仅提交工作流不会禁止直推。** 先让 main 上的 Ticket CI 成功运行一次，确认 Actions 已启用，检查名为 `ticket-ci`。

1. 在 Settings → General → Pull Requests 中允许 **Merge commits**。不要启用强制线性历史，这会阻止本项目约定的合并提交。
2. 打开 Settings → Rules → Rulesets → New ruleset → Import a ruleset，上传本地 [.github/main-ruleset.json](../.github/main-ruleset.json)。核对目标是 `refs/heads/main`，状态为 Active，绕过名单为空，保存规则。修改本地 JSON 后需要在 GitHub 同步更新。
3. 核对以下选项。如果无法导入，在同一位置新建 branch ruleset 并手工勾选。必需检查从最近运行的任务中选择 `ticket-ci`，来源选择 GitHub Actions。
4. 用一个小的文档 PR 验证。未通过检查或缺少批准时应禁止合并。请岳宏伟批准后再合并。检查执行失败时在 Actions 查看具体步骤，不要关闭保护。

| 规则 | 设置 |
|---|---|
| Require a pull request before merging | 1 人批准，要求代码所有者 @HW-Yue 审批，新增可评审提交后撤销旧批准，最近一次推送须由其他人批准 |
| Require conversation resolution | 所有评审讨论已解决 |
| Require status checks to pass | 必需检查 ticket-ci，要求分支与主线同步 |
| Allowed merge methods | 仅 Merge |
| Restrict deletions / Block force pushes | 开启 |

本仓库采用公开可见性。请勿上传真实旅客资料或密钥。详见 [GitHub 规则集可用范围与规则](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) 和 [导入规则集](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)。

## 自动检查做什么

[CI 工作流](../.github/workflows/ci.yml) 在面向 main 的 PR、main 推送和手动运行时执行同一个 [本地脚本](../tools/check.sh)。运行环境只有只读仓库权限，无需配置项目密钥。

- uv 使用锁文件运行，依赖清单和锁文件不一致则失败。
- 检查 Git 索引中常见的环境文件、数据库、虚拟环境、私钥和 IDE 文件名。此项不扫描文件内容。
- Ruff 检查 Python 代码及格式，Node 检查 public 中的 JavaScript 模块语法。
- 运行 unittest，包含领域规则、SQL 基类回滚和 OpenAPI 文档一致性。当前没有启动真实 MySQL、浏览器或外部语音服务，相关联调结果由提交人附在 PR。

普通成员从 [AGENTS.md 第六节](../AGENTS.md) 开始。每次发起 PR 会显示[评审模板](../.github/pull_request_template.md)。
