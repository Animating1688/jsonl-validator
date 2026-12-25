---
name: jsonl-validator
description: "离线校验 JSON Lines（JSONL/NDJSON）文件：逐行检查 JSON 是否合法、对象键是否重复、顶层类型是否一致、必填键是否缺失。当用户说「JSONL 报错」「NDJSON 校验」「逐行 JSON 检查」「日志/数据集 JSONL 格式不对」时使用。Offline validation of JSON Lines files: invalid JSON, duplicate object keys, mixed top-level types, and required keys."
metadata:
  version: "1.0.0"
license: Apache-2.0
---

# JSONL Validator

## When to use

Use when a `.jsonl` / `.ndjson` file is used as a dataset, log export, or
streaming input and you need to check that every line is valid JSON.

## What it checks

- Each non-empty line parses as JSON.
- Duplicate keys inside JSON objects.
- Mixed top-level types across lines (for example object then array).
- Missing required top-level keys when `--require` is supplied.
- Counts valid, invalid, and empty lines.

## Workflow

```bash
python3 scripts/jsonl_validator.py data.jsonl
python3 scripts/jsonl_validator.py data.jsonl --require id,text
python3 scripts/jsonl_validator.py data.jsonl --json
```

Review reported line numbers, fix the source, then rerun. The tool is
read-only and never modifies the file.

## Boundaries

- Offline, standard library only.
- Does not validate a full JSON Schema; it checks structure and optional
  top-level required keys.
- Does not reformat or repair JSONL.
- Empty lines are counted but not treated as errors.
