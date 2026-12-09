# 目标验收表

状态：✅ 已完成 / ⚠️ 部分完成 / ❌ 未完成。评审会逐项核验，未完成项如实标注。

| # | 立项目标 | 状态 | 证据 | 复现方式 |
|---|---|---|---|---|
| 1 | 自然语言需求 → 结构化 spec | ✅ | `src/lceda_agent/spec.py`、`tests/cases/t1_555_blinker/spec.yaml` | `lceda-agent spec validate --path tests/cases/t1_555_blinker/spec.yaml` |
| 2 | CLI 探测与统一 JSON 信封校验 | ✅ | `src/lceda_agent/backend.py`、`envelope.py` | `lceda-agent doctor` |
| 3 | 会话生命周期与 `--destroy` 清理 | ✅ | `src/lceda_agent/session.py` | 代码审阅 + W2 联调记录 |
| 4 | 自然语言 → 原理图 | ❌ | 待 W3 | — |
| 5 | 原理图 DRC 自动清零 | ❌ | 待 W3 | — |
| 6 | 自动布局布线 | ❌ | 待 W4 | — |
| 7 | PCB DRC 清零 | ❌ | 待 W4 | — |
| 8 | Gerber/BOM/PnP 导出 | ❌ | 待 W4 | — |
| 9 | 多模型可切换并实测通过 | ❌ | 待 W6 | `--model <provider>` |
| 10 | 至少 3 个可运行测试案例 | ⚠️ 仅 T1 骨架 | `tests/cases/t1_555_blinker/` | 见各案例 run.md |
| 11 | 四层板支持 | ❌ | 见 `limitations.md` | — |

## 环境状态

客户端已升级至 4.1.128，`lceda-pro doctor` 返回 `ok:true`；`open --headless true` 成功返回 sessionId，`doctor` 显示 `connected:true`，`session close --destroy` 正常回收。下一步为 W2 后端联调与 W3 原理图闭环。
