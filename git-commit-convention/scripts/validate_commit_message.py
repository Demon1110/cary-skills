#!/usr/bin/env python3
"""校验中文 Conventional Commits 提交信息。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TYPES = {
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
}

CJK_RE = re.compile(r"[\u3400-\u9fff]")
SUBJECT_RE = re.compile(
    r"^(?P<type>feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(?:\((?P<scope>[a-z0-9][a-z0-9._-]*)\))?"
    r"(?P<breaking>!)?: (?P<subject>\S.*)$"
)
PREFIX_RE = re.compile(r"^(?P<type>[A-Za-z][A-Za-z0-9-]*)(?:\([^)]*\))?!?: ")


def configure_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def read_message(args: argparse.Namespace) -> str:
    if args.message is not None and args.file is not None:
        raise ValueError("只能使用 --message 或 --file 其中一个")
    if args.message is None and args.file is None:
        raise ValueError("请提供 --message 或 --file")
    if args.message is not None:
        return args.message
    path = Path(args.file)
    if not path.is_file():
        raise ValueError(f"找不到提交信息文件：{path}")
    return path.read_text(encoding="utf-8")


def validate(text: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    message = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    if not message.strip():
        return ["提交信息为空"], warnings

    lines = message.split("\n")
    first = lines[0].rstrip()
    if not first.strip():
        return ["首行为空"], warnings

    # 保留 Git 自动生成的 Merge / Revert 提交。
    if first.startswith("Merge ") or first.startswith('Revert "'):
        return errors, warnings

    match = SUBJECT_RE.match(first)
    if not match:
        prefix = PREFIX_RE.match(first)
        if prefix and prefix.group("type").lower() not in TYPES:
            errors.append(
                f"未知 type '{prefix.group('type')}'；允许：{', '.join(sorted(TYPES))}"
            )
        else:
            errors.append(
                "首行必须符合 '<type>(<scope>): <中文描述>'，scope 可省略，type 用小写英文"
            )
        return errors, warnings

    kind = match.group("type")
    scope = match.group("scope")
    subject = match.group("subject").strip()
    breaking = bool(match.group("breaking"))

    if kind not in TYPES:
        errors.append(f"未知 type '{kind}'")

    if scope is not None:
        if len(scope) > 32:
            errors.append("scope 不能超过 32 个字符")
        if scope in {"misc", "all", "update", "code"}:
            warnings.append(f"scope '{scope}' 太模糊；请写子系统或组件")

    if not subject:
        errors.append("描述为空")
    else:
        if not CJK_RE.search(subject):
            errors.append("描述必须使用中文；type 和 scope 可以保留英文")
        if subject.endswith((".", "。")):
            errors.append("描述结尾不要加句号")
        if subject[0].isupper():
            warnings.append("描述以英文大写开头；中文描述通常不需要大写")
        if len(first) > 72:
            errors.append(f"首行 {len(first)} 个字符，超过 72 字符上限")

    if len(lines) > 1:
        if lines[1].strip():
            errors.append("描述和正文之间必须空一行")
        body_lines = lines[2:] if len(lines) > 2 else []
        for number, line in enumerate(body_lines, start=3):
            if len(line) > 100:
                warnings.append(f"正文第 {number} 行超过 100 字符")
            if line != line.rstrip():
                warnings.append(f"正文第 {number} 行有行尾空格")

        body_only = [
            line
            for line in body_lines
            if line.strip()
            and not line.startswith(("BREAKING CHANGE:", "Refs:", "Closes:"))
        ]
        if body_only and not CJK_RE.search("\n".join(body_only)):
            errors.append("正文必须使用中文说明原因；代码标识和专有名词可以保留英文")

    footer_text = "\n".join(lines)
    if breaking and "BREAKING CHANGE:" not in footer_text:
        errors.append("破坏性标记 '!' 需要在 footer 写明 'BREAKING CHANGE:'")
    if "BREAKING CHANGE:" in footer_text and not breaking:
        warnings.append("写了 BREAKING CHANGE footer，但描述里没有 '!' 标记")

    return errors, warnings


def main() -> int:
    configure_output()
    parser = argparse.ArgumentParser(description="校验中文 Git 提交信息")
    parser.add_argument("--message", help="提交信息文本")
    parser.add_argument("--file", help="提交信息文件路径")
    args = parser.parse_args()

    try:
        text = read_message(args)
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2

    errors, warnings = validate(text)
    for warning in warnings:
        print(f"警告：{warning}")
    for error in errors:
        print(f"错误：{error}", file=sys.stderr)

    if errors:
        print("未通过：提交信息不符合规范", file=sys.stderr)
        return 1

    first = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n").split("\n")[0]
    print(f"通过：{first}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
