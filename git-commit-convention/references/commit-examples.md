# 中文提交示例

## 好例子

```text
feat(bluetooth): 新增 WebP 预览并回退 PNG
fix(bloom): 修复全屏特效遮挡桌面图标
refactor(ports): 将 bluetooth.list 改由 BluetoothPort 提供
docs: 统一预览图为单张 WebP
build(hub): 组件 ID 重命名后重新打包
```

描述写清用户可见结果或技术结果，用中文，不加句号，不超过 72 个字符。type 和 scope 保留英文，代码标识、产品名、技术名词可以保留原文。

## 正文

当原因、取舍或迁移方式不能从代码直接看出来时，加正文：

```text
fix(bluetooth): 合并经典与 LE 端点，避免设备重复显示

先收集两类端点再统一分组，避免 Windows 同时通过经典蓝牙和 LE
暴露同一设备时出现两条记录。
```

正文与描述之间空一行，说明 why，不重复代码已经表达的 what。

## Footer

```text
fix(ui): 将组件卡片限制在任务栏上方

按工作区而不是整个显示器计算边界，避免卡片被任务栏挡住。

Refs: #128
```

```text
feat(sdk)!: 将 shell.rename 改名为 shell.renameFiles

BREAKING CHANGE: 调用 shell.rename 的组件需要改用
shell.renameFiles，并处理相同的逐项结果结构。
```

## 拆分提交

这些情况应该拆开：

- 一个行为变更和一个无关的格式化改动。
- 一个重构和藏在里面的 Bug 修复。
- 源码改动和无关的文档修改。
- 同一仓库里两个互不相关的组件。

这些情况可以放在一起，因为它们必须同时落地，仓库才能保持可用：

- WinWidgetHub 的组件源码、重建的 `.fwz` 和 `widgets.json`。
- API 改名及其 SDK 声明、实现、测试和文档。
- 数据库结构变更和让新结构可用的迁移。

## 坏例子

```text
update
fix bug
WIP
asdf
added: 新增蓝牙模块
feat: Added a new Bluetooth module.
feat: 新增功能并修复之前的 Bug
```

问题分别是：没有信息量、未完成就提交、使用旧 type、描述不是中文、结尾有句号、一条提交做了两件事。

## 中文边界

- 描述和正文用中文。
- type、scope、代码标识、API 名、文件名保留英文。
- 不要中英文混在一句描述里；`feat: 新增 WebP 预览` 可以接受，`feat: add 新预览` 不行。
- 提交前用 `validate_commit_message.py` 检查，避免英文描述或超长首行漏过去。
