# 多模型验证矩阵

规则：同一作品版本 + 同一组测试样例，只统计实测通过；同一厂商只计一次。

当前状态：**尚未实测**。客户端未升级到 4.1.70+，CLI 不可用，按赛事要求不得填写未验证结果。

| 厂商 | 模型名称 | 版本 | 测试样例 | 运行命令 | 结果 | 运行记录 |
|---|---|---|---|---|---|---|
| A | 待填 | 待填 | T1 | `lceda-agent build tests/cases/t1_555_blinker --model a` | 待实测 | — |
| B | 待填 | 待填 | T1 | `lceda-agent build tests/cases/t1_555_blinker --model b` | 待实测 | — |
| C | 待填 | 待填 | T1 | `lceda-agent build tests/cases/t1_555_blinker --model c` | 待实测 | — |

## 接入约定

- 统一接口：`llm/base.py` 提供 `complete(messages, tools) -> tool_calls`
- 厂商差异（function calling 格式、流式、token 上限）在适配层吸收
- API Key 只从环境变量或 `.env` 读取，`.env` 已在 `.gitignore` 中
