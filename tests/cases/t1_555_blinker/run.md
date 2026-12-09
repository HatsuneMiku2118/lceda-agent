# T1 555 呼吸灯 —— 运行说明

## 前置条件

- 嘉立创EDA专业版 4.1.70+ 已安装并可正常启动
- 客户端处于半离线模式，工程目录在 `APP_PROJECT_DIR` 白名单内
- 本机 Python 3.11+

## 运行命令

```bash
lceda-agent spec validate --path tests/cases/t1_555_blinker/spec.yaml
lceda-agent doctor
```

当前阶段仅提供 `doctor` 与 `spec validate`；`build` / `verify` / `export` 在 W2–W4 实现。

## 预期输出

- `spec validate`：`ok: true`，`problems: []`
- `doctor`：`cli_available: true`，`doctor.value.connected` 在编辑器窗口打开时为 `true`

## 预期结果

| 项 | 预期 |
|---|---|
| 原理图 DRC 违规数 | 0 |
| PCB DRC 违规数 | 0 |
| 所有器件 LCSC 编号 | 非空且形如 `C\d+` |
| 网表网络 | 与 spec.yaml 的 nets 一致 |
| 导出产物 | Gerber.zip / BOM.xlsx / PnP.csv / netlist.net / sch.png 均存在且非空 |

## 待回填

`expected.json` 中的 `component_count` 与 `bom_rows` 为 `null`，须首次端到端真跑通后按实测值回填，并保留对应 `runs/<run_id>/` 证据。
