# 仓库检查配置

提交前先读目标仓库的 `README`、`CONTRIBUTING` 和 CI 配置。下面是这两个仓库已知的检查命令，不能替代仓库自己的最新说明。

## WinWidget（Rust 桌面端）

按改动范围运行对应检查；发布流水线的完整检查是：

```bash
cargo fmt --all --check
cargo clippy --all-targets -- -D warnings
cargo test
python3 scripts/check-arch.py
python3 scripts/gen-api-spec.py --check
```

只改核心逻辑时，`cargo test --lib` 可以作为快速内循环；碰到模块依赖或控制中心 API 时，不要跳过架构检查和 API 检查。

常用 scope：`core`、`runtime`、`platform`、`ui`、`bluetooth`、`bloom`、`ports`、`package`、`market`、`ci`、`docs`。

示例：

```text
feat(bluetooth): 新增 WebP 预览并回退 PNG
fix(bloom): 修复全屏特效遮挡桌面图标
refactor(ports): 将 bluetooth.list 改由 BluetoothPort 提供
perf(package): 清理资源后缩小发布包
```

## WinWidgetHub（组件市场）

改组件源码、manifest 或构建产物后：

```bash
node scripts/build.mjs
node scripts/build.mjs --check
node scripts/check.mjs
```

`widgets/*.fwz` 和 `widgets.json` 是有意提交的构建产物。组件源码变化后，重建包和清单应与源码放在同一个逻辑提交里；提交前必须跑 `check.mjs`。

常用 scope：`market`、`pages`、`docs`、`sdk`、`ci`，或具体组件 id，例如 `batch-rename`、`web-open`。

示例：

```text
feat(web-open): 新增按站点选择浏览器
fix(batch-rename): 执行前拒绝 Windows 保留名
refactor(hub): 组件 ID 改为唯一短名
build(hub): 组件 ID 重命名后重新打包
docs: 说明 WebP 预览回退规则
```

组件 id 保持唯一短名，不要加 `demon.`、`fullwidget.` 这类作者或项目前缀。

## 报告

完成后报告实际生成的 commit hash、提交信息和已运行的检查。没有运行的检查要明确说明，不要暗示已经通过。
