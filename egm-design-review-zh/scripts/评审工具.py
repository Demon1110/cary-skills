#!/usr/bin/env python3
"""大象金鱼·中文精简版 工具脚本。

两个命令：
    新建   建档，生成草案与台账骨架
    校验   生成评审包；有报告时统计问题、核对台账、判定是否收敛

用法：
    python 评审工具.py 新建 订单幂等 --标题 "订单接口幂等改造" --对象 技术
    python 评审工具.py 校验 docs/设计/订单幂等
    python 评审工具.py 校验 docs/设计/订单幂等/评审/round-01

退出码：0 正常；1 校验不通过；2 参数或结构错误。
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

阻塞, 重要, 次要, 表达 = "阻塞", "重要", "次要", "表达"
严重度顺序 = (阻塞, 重要, 次要, 表达)
草案名 = "草案.md"
台账名 = "台账.md"
评审包名 = "评审包.md"
清单名 = "清单.json"
评审目录名 = "评审"
最大轮次 = 3
要求连续洁净 = 2


def out(msg: str = "") -> None:
    print(msg)


def err(msg: str) -> None:
    print("× " + msg, file=sys.stderr)


def 读(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def 写(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def 规整标识(raw: str) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff\-.]+", "-", raw.strip())
    s = re.sub(r"-{2,}", "-", s).strip("-._")
    return s or "未命名设计"


def 表格行(text: str) -> list[list[str]]:
    """抽取所有 markdown 表格行（去掉表头与分隔行由调用方处理）。"""
    rows: list[list[str]] = []
    for line in text.splitlines():
        s = line.strip()
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows


def 键值表(text: str) -> dict[str, str]:
    """读两列键值表：| 键 | 值 |。"""
    data: dict[str, str] = {}
    for cells in 表格行(text):
        if len(cells) == 2:
            data[cells[0]] = cells[1]
    return data


# ---------------------------------------------------------------- 新建

草案骨架 = """# {标题}

| 项 | 内容 |
| --- | --- |
| 设计标识 | {标识} |
| 对象类型 | {对象} |
| 版本 | v0.1 |
| 最后修改 | {日期} |
| 状态 | 起草中 |

## 1 问题与目标

### 1.1 要解决的问题

（一句话：谁、在什么场景、现在付出什么代价。不写方案。）

### 1.2 目标

（每条都能对应到 1.5 的成功判据。）

### 1.3 非目标

（至少一条是真正有人想做、这次明确不做的。）

### 1.4 约束

（时间、人力、技术栈、合规，带具体数字或名单。）

### 1.5 成功判据

（第三人按它就能判定成败，不要写"体验更好"。）

### 1.6 已否决方案

（每条写否决理由 + 什么条件下重新考虑。）

### 1.7 显式假设

（编号 A1、A2……，每条写清不成立时的影响。）

## 2 现状与依据

（能被代码或数据验证的现状，不写想象。）

## 3 方案

（取舍进第 8 节决策记录；每句判断要么有依据，要么标 `A#`。）

## 4 接口与数据

## 5 失败、并发与可观测

## 6 迁移与回滚

## 7 测试计划

（每条对应一个具体风险。）

## 8 决策记录

| 决策 | 理由 | 代价 | 依据 |
| --- | --- | --- | --- |

## 附：涉及文件

（写反引号路径，例如 `src/order/service.py`，会自动进评审白名单。）
"""

台账骨架 = """# 裁决台账 · {标题}

## 一、问题与裁决

| 编号 | 轮次 | 严重度 | 裁决 | 理由或证据 | 处置 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |

## 二、收敛记录

| 轮次 | 阻塞 | 重要 | 次要 | 表达 | 本轮洁净 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |

## 三、实现边界

| 项 | 内容 |
| --- | --- |
| 依据版本 | |
| 总轮次 | |
| 末尾连续洁净轮数 | |
| 人已批准 | 否 |
| 批准人与日期 | |
| 允许修改的路径 | |
| 禁止触碰 | |
| 完成判据 | |
| 已知小问题 | |
"""


def 命令新建(args) -> int:
    根 = Path(args.根).resolve()
    标识 = 规整标识(args.标识)
    设计目录 = 根 / 标识
    草案 = 设计目录 / 草案名
    if 草案.exists():
        err(f"已存在：{草案}")
        return 2
    日期 = dt.date.today().isoformat()
    标题 = args.标题 or 标识
    写(草案, 草案骨架.format(标题=标题, 标识=标识, 对象=args.对象, 日期=日期))
    写(设计目录 / 台账名, 台账骨架.format(标题=标题))
    (设计目录 / 评审目录名).mkdir(parents=True, exist_ok=True)
    out(f"已建档：{设计目录}")
    out(f"  草案：{草案名}    台账：{台账名}    评审目录：{评审目录名}/")
    out("下一步：逐节写草案，写完用 校验 生成评审包。")
    return 0


# ---------------------------------------------------------------- 白名单

路径样式 = re.compile(r"`([^`\n]+)`")
像路径 = re.compile(r"(/|\\|\.(?:py|js|ts|java|go|rs|sql|yml|yaml|json|md|toml|sh|tsx|jsx|vue|kt|cs|rb|php|c|h|cpp)$)")


def 收集白名单(草案文本: str, 设计目录: Path) -> tuple[list[str], list[str], list[str]]:
    """返回（白名单、越界、缺失）。"""
    候选: list[str] = []
    for raw in 路径样式.findall(草案文本):
        s = raw.strip()
        if not s or s.startswith(("http://", "https://", "A")):
            continue
        if not 像路径.search(s):
            continue
        候选.append(s)

    白名单: list[str] = []
    越界: list[str] = []
    缺失: list[str] = []
    基准 = [Path.cwd(), 设计目录, 设计目录.parent, 设计目录.parent.parent]
    for s in dict.fromkeys(候选):
        p = Path(s)
        if p.is_absolute() or ".." in p.parts:
            越界.append(s)
            continue
        if any((b / p).exists() for b in 基准):
            白名单.append(s)
        else:
            缺失.append(s)
    return 白名单, 越界, 缺失


评审包正文 = """# 评审包 · {轮次}

你是本次评审的评审者，只读下列文件，不读其他文件，不改任何文件。

| 项 | 内容 |
| --- | --- |
| 设计标识 | {标识} |
| 对象类型 | {对象} |
| 轮次 | {轮次} |
| 草案 | {草案路径} |
| 只读白名单 | 见下 |

## 一、可读文件

1. `{草案路径}`（全文）
{白名单行}

清单外文件一律不读。确实需要时，在报告里写"需要额外文件：路径 + 理由"，状态标 `缺料`。

## 二、报告要求

写到 `{报告路径}`，结构如下：

```
# {视角} · {轮次}

| 项 | 内容 |
| --- | --- |
| 评审者 | {视角} |
| 轮次 | {轮次} |
| 范围 | 全文件 |
| 状态 | 完成 |

## 覆盖声明
- 已读：…
- 未读：…

## 问题

| 编号 | 严重度 | 位置 | 问题 | 依据 | 建议 |
| --- | --- | --- | --- | --- | --- |
| F1 | 重要 | §4.2 | … | §2 非目标第 3 条 | … |
```

- 没有问题就在"问题"下写"（未发现问题）"，不要留空。
- 严重度只取：`阻塞`、`重要`、`次要`、`表达`。
- 材料读不到、必需文件缺失，状态写 `缺料`，并说明哪些判断因此做不了；`缺料` 状态下不给结论。

## 三、禁令

- 不评价文档作者，不写风格偏好，不写"建议加强测试/补充文档"这类不可验收项。
- 不写无法验证的猜测；要写就给出具体路径或行号。
- 不引用本轮之前任何结论，也不要猜测设计背景。
"""


def 命令校验(args) -> int:
    目标 = Path(args.路径).resolve()
    设计目录 = None
    轮次目录 = None
    if (目标 / 草案名).exists():
        设计目录 = 目标
    else:
        for 候选 in (目标.parent, 目标.parent.parent):
            if (候选 / 草案名).exists():
                设计目录 = 候选
                轮次目录 = 目标
                break
    if 设计目录 is None:
        err(f"找不到 {草案名}：{目标}")
        return 2

    草案路径 = 设计目录 / 草案名
    草案文本 = 读(草案路径)
    元信息 = 键值表(草案文本)
    对象 = 元信息.get("对象类型", "技术") or "技术"
    标识 = 元信息.get("设计标识", 设计目录.name) or 设计目录.name

    白名单, 越界, 缺失 = 收集白名单(草案文本, 设计目录)

    评审根 = 设计目录 / 评审目录名
    评审根.mkdir(parents=True, exist_ok=True)
    if 轮次目录 is None:
        已有 = sorted([d for d in 评审根.iterdir() if d.is_dir()])
        轮次目录 = 已有[-1] if 已有 else 评审根 / "round-01"
    轮次目录.mkdir(parents=True, exist_ok=True)
    轮次 = 轮次目录.name

    白名单行 = "\n".join(f"{i}. `{p}`" for i, p in enumerate(白名单, 2)) or "（草案未引用清单内文件）"
    报告路径 = str(轮次目录).replace("\\", "/") + "/<视角>.md"
    写(
        轮次目录 / 评审包名,
        评审包正文.format(
            轮次=轮次, 标识=标识, 对象=对象,
            草案路径=str(草案路径).replace("\\", "/"),
            白名单行=白名单行, 报告路径=报告路径, 视角="旁观者/批评者/实施者",
        ),
    )
    写(
        评审根 / 清单名,
        json.dumps(
            {"设计": 标识, "对象": 对象, "轮次": 轮次, "白名单": 白名单, "越界": 越界, "缺失": 缺失},
            ensure_ascii=False, indent=2,
        ),
    )

    out(f"评审包：{轮次目录 / 评审包名}")
    out(f"白名单：{len(白名单)} 项" + (f"，越界 {len(越界)} 项，缺失 {len(缺失)} 项" if (越界 or 缺失) else ""))
    for p in 越界:
        out(f"  ! 越界（需人批准才能放行）：{p}")
    for p in 缺失:
        out(f"  ! 缺失（草案引用了但找不到）：{p}")

    # 统计各轮
    轮次列表 = sorted([d for d in 评审根.iterdir() if d.is_dir()])
    台账文本 = 读(设计目录 / 台账名) if (设计目录 / 台账名).exists() else ""
    台账 = {}
    for cells in 表格行(台账文本):
        if len(cells) >= 7 and re.fullmatch(r"F[\w\-]*", cells[0] or ""):
            台账[cells[0]] = {"严重度": cells[2], "状态": cells[6]}

    统计 = []
    问题集 = []
    有缺料 = False
    for rd in 轮次列表:
        报告 = [p for p in rd.glob("*.md") if p.name != 评审包名]
        计数 = {s: 0 for s in 严重度顺序}
        本报告有缺料 = False
        for f in 报告:
            t = 读(f)
            meta = 键值表(t)
            if meta.get("状态", "").strip() == "缺料":
                本报告有缺料 = True
            区块 = t.split("## 问题", 1)[-1] if "## 问题" in t else t
            for cells in 表格行(区块):
                if len(cells) < 6 or cells[0] in ("编号", "Finding"):
                    continue
                sev = cells[1]
                if sev in 计数:
                    计数[sev] += 1
                    问题集.append((cells[0], sev, rd.name))
        洁净 = 计数[阻塞] == 0 and 计数[重要] == 0 and not 本报告有缺料 and bool(报告)
        有缺料 = 有缺料 or 本报告有缺料
        统计.append({"轮次": rd.name, "报告数": len(报告), "缺料": 本报告有缺料, **计数, "洁净": 洁净})

    if not 统计:
        out("尚无评审报告，只生成了评审包。")
        return 0

    out("")
    out("轮次      报告  阻塞  重要  次要  表达  洁净")
    for s in 统计:
        out(f"{s['轮次']:<8}  {s['报告数']:>3}  {s['阻塞']:>4}  {s['重要']:>4}  {s['次要']:>4}  {s['表达']:>4}  {'是' if s['洁净'] else '否'}")

    未结 = []
    for 编号, rec in 台账.items():
        if rec["严重度"] in (阻塞, 重要) and rec["状态"] not in ("已结", "已解决"):
            未结.append(f"{编号}（{rec['严重度']}，台账状态={rec['状态']}）")
    for 编号, sev, rn in 问题集:
        if sev in (阻塞, 重要) and 编号 not in 台账:
            未结.append(f"{编号}（{sev}，{rn}）报告里有、台账里没有")
    if 未结:
        out("")
        out("未结的阻塞/重要：")
        for x in 未结:
            out("  - " + x)

    末尾 = 0
    for s in reversed(统计):
        if s["洁净"]:
            末尾 += 1
        else:
            break
    out("")
    if 有缺料:
        out("结论：有报告处于缺料状态，本轮不算数，补齐材料后重派。")
        return 1
    if 统计[-1]["洁净"] and 未结:
        out("结论：假收敛。本轮报告洁净，但台账里仍有未结的阻塞/重要，不能算收敛。")
        return 1
    if 末尾 >= 要求连续洁净:
        out(f"结论：已收敛（末尾连续 {末尾} 轮洁净，共 {len(统计)} 轮）。可以填实现边界、请人批准。")
        return 0
    if len(统计) >= 最大轮次:
        out(f"结论：已达 {最大轮次} 轮上限仍未连续 {要求连续洁净} 轮洁净。停止自动化，把报告与台账交人。")
        return 1
    out(f"结论：未收敛（末尾连续洁净 {末尾} 轮，需 {要求连续洁净} 轮）。按台账改草案，然后开下一轮。")
    return 0


# ---------------------------------------------------------------- 入口

def 主() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    p = argparse.ArgumentParser(prog="评审工具", description="大象金鱼·中文精简版")
    sub = p.add_subparsers(dest="命令", required=True)

    n = sub.add_parser("新建", aliases=["init"], help="建档")
    n.add_argument("标识")
    n.add_argument("--标题", default="")
    n.add_argument("--对象", default="技术", choices=("技术", "产品"))
    n.add_argument("--根", default="docs/设计")
    n.set_defaults(func=命令新建)

    c = sub.add_parser("校验", aliases=["check"], help="生成评审包并判定收敛")
    c.add_argument("路径")
    c.set_defaults(func=命令校验)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(主())