#!/usr/bin/env python3
"""Offline JSON Lines (JSONL/NDJSON) validator.

Checks each non-empty line for valid JSON, duplicate object keys, top-level
type consistency, and optional required keys. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Issue:
    line: int
    code: str
    message: str


@dataclass
class Report:
    path: str
    total_lines: int = 0
    valid_lines: int = 0
    invalid_lines: int = 0
    empty_lines: int = 0
    top_level_type: str | None = None
    issues: list[Issue] = field(default_factory=list)


def _parse_line(line: str) -> tuple[object, list[str]]:
    duplicates: list[str] = []

    def hook(pairs):
        seen: set[str] = set()
        for key, _value in pairs:
            if key in seen:
                duplicates.append(key)
            seen.add(key)
        return dict(pairs)

    value = json.loads(line, object_pairs_hook=hook)
    return value, duplicates


def validate(
    path: Path,
    *,
    required: list[str] | None = None,
    max_errors: int = 50,
) -> Report:
    required = required or []
    report = Report(path=str(path))
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    first_type: str | None = None
    for line_number, raw in enumerate(text.splitlines(), start=1):
        report.total_lines += 1
        line = raw.strip()
        if not line:
            report.empty_lines += 1
            continue
        try:
            value, duplicates = _parse_line(line)
        except json.JSONDecodeError as exc:
            report.invalid_lines += 1
            if len(report.issues) < max_errors:
                report.issues.append(
                    Issue(line_number, "invalid-json", f"JSON 解析失败: {exc.msg}")
                )
            continue
        report.valid_lines += 1
        current_type = type(value).__name__
        if first_type is None:
            first_type = current_type
            report.top_level_type = current_type
        elif current_type != first_type:
            if len(report.issues) < max_errors:
                report.issues.append(
                    Issue(
                        line_number,
                        "mixed-top-level-type",
                        f"顶层类型为 {current_type}，首行为 {first_type}",
                    )
                )
        for key in duplicates:
            if len(report.issues) < max_errors:
                report.issues.append(
                    Issue(line_number, "duplicate-key", f"重复的对象键: {key}")
                )
        if required and isinstance(value, dict):
            missing = [key for key in required if key not in value]
            for key in missing:
                if len(report.issues) < max_errors:
                    report.issues.append(
                        Issue(line_number, "missing-required-key", f"缺少必填键: {key}")
                    )
        elif required and not isinstance(value, dict):
            if len(report.issues) < max_errors:
                report.issues.append(
                    Issue(line_number, "required-keys-need-object", "顶层不是对象，无法检查必填键")
                )
    return report


def render_text(report: Report) -> str:
    lines = [
        f"File: {report.path}",
        f"Total lines: {report.total_lines}",
        f"Valid lines: {report.valid_lines}",
        f"Invalid lines: {report.invalid_lines}",
        f"Empty lines: {report.empty_lines}",
        f"Top-level type: {report.top_level_type or 'n/a'}",
        f"Issues: {len(report.issues)}",
    ]
    for issue in report.issues:
        lines.append(f"- line {issue.line}: {issue.code}: {issue.message}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate JSON Lines files offline.")
    parser.add_argument("path", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--require", default="", help="逗号分隔的必填顶层键，例如 id,text")
    parser.add_argument("--max-errors", type=int, default=50)
    args = parser.parse_args()
    if not args.path.is_file():
        print(f"Error: file not found: {args.path}", file=sys.stderr)
        return 2
    required = [item.strip() for item in args.require.split(",") if item.strip()]
    report = validate(args.path, required=required, max_errors=max(1, args.max_errors))
    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    return 0 if not report.issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
