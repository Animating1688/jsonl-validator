# jsonl-validator

离线校验 JSON Lines（JSONL/NDJSON）文件的格式问题，适合数据集、日志导出和流式输入。Offline validation for JSON Lines (JSONL/NDJSON) files used as datasets, log exports, or streaming input.

## 为什么需要它 / Why

JSONL 每行一个 JSON，但常见问题包括：某行不是合法 JSON、对象里有重复键、不同行的顶层类型不一致、缺少下游要求的必填字段。这个工具会报告具体行号和问题类型，方便批量修复。

Each JSONL line should be valid JSON, but common problems include invalid JSON, duplicate object keys, mixed top-level types, and missing required fields. The tool reports line numbers and issue types so you can fix them in batches.

## 它做什么 / What it does

- 逐行检查 JSON 是否合法；Check each line is valid JSON.
- 检查对象中的重复键；Detect duplicate object keys.
- 检查顶层类型是否一致；Check top-level type consistency.
- 可选检查必填顶层键；Optionally check required top-level keys.
- 统计有效行、无效行和空行；Count valid, invalid, and empty lines.
- 输出文本或 JSON 报告。Print a text or JSON report.

## 快速开始 / Quick start

```bash
python3 scripts/jsonl_validator.py data.jsonl
python3 scripts/jsonl_validator.py data.jsonl --require id,text
python3 scripts/jsonl_validator.py data.jsonl --json
```

## 看懂报告 / Reading the report

```text
File: data.jsonl
Total lines: 100
Valid lines: 98
Invalid lines: 1
Empty lines: 1
Top-level type: dict
Issues: 1
- line 42: invalid-json: JSON 解析失败: Expecting ',' delimiter
```

## 边界 / Boundaries

- 只读、离线，不修改文件；Read-only and offline; no file changes.
- 只使用 Python 标准库；Python standard library only.
- 不做完整 JSON Schema 校验；Not a full JSON Schema validator.
- 空行会被统计，但不视为错误；Empty lines are counted but not treated as errors.

## 运行测试 / Tests

```bash
python3 -m unittest discover -s tests -v
```

## 版本与许可 / Version and license

- 当前版本 / Current version：`1.0.1`
- 许可 / License：Apache License 2.0（见 `LICENSE`）
