---
name: git-commit-convention
description: "标准化 Git 提交与推送：用中文写 Conventional Commits 提交信息，原子提交，提交后立即推送，并处理推送失败、分支命名和提交前检查。用户要求 commit/push、写或审查提交信息、提到“提交规范 / commit 规范 / git 规范”时使用。"
---

# Git 提交规范

## 核心原则

每完成一个独立任务单元，立即 `commit` + `push`，不把多个改动堆在本地。

一次提交只做一件事；提交信息用中文写清楚“做了什么、为什么”；推送失败先诊断再重试，不覆盖别人的提交。

> 参考 [relunctance/git-standards-skill](https://github.com/relunctance/git-standards-skill) 的原子提交与即时推送原则。本技能按中文提交习惯调整，并对推送失败处理做了安全收敛：不自动写 token、不扫描代理端口、不强制推送。

## 提交格式

```text
<type>(<scope>): <中文简短描述>

[可选：中文正文，说明 why]

[可选：footer]
```

`scope` 可省略。省略时写成：

```text
<type>: <中文简短描述>
```

- `type` 用下方表格中的英文小写关键字。
- `scope` 可选，英文小写，限定 `a-z`、`0-9`、`.`、`_`、`-`；写子系统或组件，不写文件路径。
- 描述必须是中文，简洁明确，不超过 72 个字符。
- 描述结尾不加句号或中文句号。
- 正文与描述之间空一行；正文说明为什么改，不重复代码已经表达的“改了什么”。
- 破坏性变更在 type 或 scope 后加 `!`，并在 footer 写 `BREAKING CHANGE: <迁移说明>`。

## Type 列表

| Type | 适用场景 | 中文示例 |
|---|---|---|
| `feat` | 新功能或新的用户可见行为 | `feat: 新增蓝牙设备电量展示` |
| `fix` | 修复 Bug 或回归 | `fix: 修复搜索空数组报错` |
| `docs` | 只改文档 | `docs: 更新组件开发指南` |
| `style` | 只改格式，不影响功能 | `style: 统一代码缩进` |
| `refactor` | 重构，不修 Bug 也不加功能 | `refactor: 拆分配置加载逻辑` |
| `perf` | 性能或体积优化 | `perf: 优化蓝牙扫描延迟` |
| `test` | 测试或测试数据 | `test: 补充批量重命名边界用例` |
| `build` | 构建脚本、依赖、打包或产物（本项目扩展） | `build: 重新打包组件` |
| `ci` | CI/CD 配置 | `ci: 新增 GitHub Actions 检查` |
| `chore` | 杂项、依赖、工具、忽略规则 | `chore: 更新依赖版本` |
| `revert` | 回滚之前的提交 | `revert: 回滚 abc1234` |

不要使用 `added`、`delete`、`update`、`fixed` 这类旧前缀。按真实意图映射：新增用 `feat`，删除无用代码用 `chore` 或 `refactor`，修复用 `fix`。

## 提交规则

1. **原子性**：一个 commit 只做一件事。新功能和 Bug 修复同时存在时，先 `git stash` 其中一个，分别提交。
2. **中文**：描述和正文用中文；type、scope、代码标识、专有名词保留英文。
3. **简洁**：描述不超过 72 个字符，不用“update”“fix bug”“WIP”“asdf”这类无信息量的文字。
4. **完成后再提交**：不要把未完成的工作提交上去；未完成时用 `git stash` 暂存。
5. **正文写 why**：代码已经说明 what，正文补充原因、取舍、影响或迁移方式。
6. **不混入无关文件**：不提交 `.env`、密钥、日志、编辑器状态、临时截图、构建缓存，除非仓库明确跟踪。
7. **不篡改历史**：已经推送的提交不要 `amend`；需要修正时新建提交，除非用户明确要求重写历史。

### 好例子

```text
feat: 新增 mflow client 集成 recall 流程
fix: 修复 LanceDB 向量更新后 stale 的问题
docs: 更新 hawk-bridge v2 架构文档
refactor(ports): 将 bluetooth.list 改由 BluetoothPort 提供
build(hub): 组件 ID 重命名后重新打包
```

### 坏例子

```text
update
fix bug
WIP
asdf
added: 新增蓝牙模块
feat: Added a new Bluetooth module.
feat: 新增功能并修复之前的 Bug
```

最后一条把两件事塞进一个提交；拆成 `feat: ...` 和 `fix: ...` 两条。

## 工作流

```bash
git status --short          # 查看改动
git diff                    # 确认未暂存内容
git diff --cached           # 确认已暂存内容
git add <相关文件>          # 只暂存本次任务的文件
git commit -m "<type>: <中文描述>"
git push                    # 独立任务完成后立即推送
git status                  # 确认工作区干净、没有未推送提交
git log origin/main..HEAD --oneline   # 确认没有遗留未推送提交
```

提交前检查：

- 改动是否属于同一个独立任务？
- 描述是否是中文、是否不超过 72 个字符？
- 是否有不该提交的文件？
- 正文是否说明了 why，而不是重复 what？
- 提交前检查是否已经运行？

## 暂存与排除

- 优先使用明确路径：`git add path/to/file`，不要无脑 `git add -A`。
- 如果暂存区混入了无关文件，先 `git restore --staged <file>`，再重新提交。
- 已被 `.gitignore` 忽略但仍在版本库中的文件，用 `git rm --cached <file>` 从索引移除，保留本地文件。
- WinWidgetHub 的 `widgets/*.fwz` 和 `widgets.json` 是有意提交的构建产物；组件源码变化后应重建并一起提交。
- WinWidget 的 `target/`、本地临时预览目录、打包输出不要提交。

## 提交信息校验

提交前运行技能自带校验器：

```bash
python scripts/validate_commit_message.py --message "feat: 新增蓝牙设备电量展示"
python scripts/validate_commit_message.py --file .git/COMMIT_EDITMSG
```

校验器会拒绝：非中文描述、非中文正文、未知 type、格式错误、结尾句号、超过 72 个字符、正文前缺少空行、`!` 破坏性标记缺少 `BREAKING CHANGE:` footer。Merge 提交和 Git 自动生成的 `Revert "..."` 提交会跳过校验。

## 推送与失败处理

默认在每次独立提交后立即推送。用户明确说“只提交、不推送”时，停留在 commit，并在结果里说明尚未 push。

推送失败时按错误类型处理，不要盲目重试：

| 错误 | 处理 |
|---|---|
| timeout / connection refused | 检查现有代理配置：`git config --get http.proxy`、环境变量 `HTTP_PROXY` / `HTTPS_PROXY`；使用已有代理后重试。没有可用代理时请用户提供，不自动扫描端口。 |
| authentication failed | 运行 `gh auth status` 或检查 `git credential`；请用户完成登录或授权。不要把 token 写入仓库、提交信息或日志。 |
| remote 不存在 | 运行 `git remote -v`，确认 remote URL 和分支名后再推送。 |
| 非快进（rejected） | 先 `git fetch`，查看差异后合并或变基；不要直接强推。 |

禁止 force push。只有用户明确要求清理历史、且确认分支没有其他人工作时，才使用 `git push --force-with-lease`。

## 分支命名

```text
<type>/<short-description>
```

示例：`feat/user-auth`、`fix/lance-error`、`docs/api-design`、`chore/update-deps`。

规则：全小写，用 `-` 分隔，不用 `_`，不超过 3 个词。

常用操作：

```bash
git switch -c feat/new-feature
git push -u origin HEAD
git branch -d feat/new-feature
git push origin --delete feat/new-feature
```

## 常见场景

**修 Bug 时发现新功能也要做**：先 `git stash push -m "WIP: 新功能"`，提交并推送 `fix`，再 `git stash pop` 继续。

**提交后发现漏了同一任务的改动**：如果还没推送，可以 `git add <遗漏文件>` 后 `git commit --amend --no-edit`；已经推送则新建一条提交。

**回滚**：

```bash
git revert <hash>          # 推荐：生成一条可审计的回滚提交
git reset --soft HEAD~1    # 仅撤销本地未推送提交，保留改动
```

**查看未推送提交**：

```bash
git log origin/main..HEAD --oneline
git cherry -v origin/main
```

## 项目检查

提交前阅读目标仓库的 `README`、`CONTRIBUTING` 和 CI 配置，运行对应检查；没有实际运行就不要声称通过。已知仓库的命令见 [references/repo-profiles.md](references/repo-profiles.md)。

## 参考文件

- `scripts/validate_commit_message.py`：中文提交信息校验器。
- `references/repo-profiles.md`：WinWidget 与 WinWidgetHub 的检查命令、scope 和示例。
- `references/commit-examples.md`：更多中文提交、正文、footer 和拆分示例。
