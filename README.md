# jsonl-validator

离线校验 JSON Lines（JSONL/NDJSON）文件的格式问题，适合数据集、日志导出和流式输入。

## 为什么需要它

JSONL 每行一个 JSON，但常见问题包括：某行不是合法 JSON、对象里有重复键、不同行的顶层类型不一致、缺少下游要求的必填字段。这个工具会报告具体行号和问题类型，方便批量修复。

## 它做什么

- 逐行检查 JSON 是否合法；
- 检查对象中的重复键；
- 检查顶层类型是否一致；
- 可选检查必填顶层键；
- 统计有效行、无效行和空行；
- 输出文本或 JSON 报告。

## 快速开始

```bash
python3 scripts/jsonl_validator.py data.jsonl
python3 scripts/jsonl_validator.py data.jsonl --require id,text
python3 scripts/jsonl_validator.py data.jsonl --json
```

## 看懂报告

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

## 边界

- 只读、离线，不修改文件；
- 只使用 Python 标准库；
- 不做完整 JSON Schema 校验；
- 空行会被统计，但不视为错误。

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

## 版本与许可

- 当前版本：`1.0.0`
- 许可：Apache License 2.0（见 `LICENSE`）
