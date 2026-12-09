# lceda-agent

#嘉立创EDA AI生态热身赛

输入一段自然语言硬件需求，Agent 自主完成：需求澄清 → 器件选型 → 建工程 → 画原理图 → 原理图 DRC → PCB 布局布线 → PCB DRC → 导出 Gerber/BOM/坐标文件 → 输出可核验的验收报告。

参赛赛道：**AI Agent 赛道 · 独立 Agent 形态**。作品主体是可安装、可命令行调用的 Agent 代码，板子只是运行证据。

## 当前状态

W1 仓库骨架阶段，已实现：

- `Backend`：客户端可执行文件探测（`lceda-pro` / `easyeda-pro`）、版本比对、统一 JSON 信封解析、每步调用落盘 `runs/<run_id>/`
- `session`：会话上下文管理器，异常路径也执行 `session close --destroy`
- `spec`：结构化需求加载与校验
- `doctor` / `probe` / `spec validate` 三个 CLI 子命令
- 离线单元测试

环境已验证：客户端 4.1.128，`doctor` 返回 `ok:true`，`open`/`session close --destroy` 会话链路打通（`connected:true`）。

## 这是什么 / 解决什么问题

硬件工程师与学生做小批量板卡时，重复劳动集中在选型、建工程、画原理图、布局布线、导出生产资料。本项目把这些步骤做成模型无关的三段管线：

```
自然语言需求
   ↓ Planner   需求 → 结构化 spec（器件 / 网络 / 约束）
spec.yaml
   ↓ Builder   确定性代码：spec → 原理图 → PCB
   ↓ Verifier  断言：DRC / 网表 / BOM / 产物
验收报告
```

模型只负责想清楚要什么，不负责怎么点；`spec → 板子` 是确定性 API 调用，保证可复现。

## 使用场景

- 目标用户：硬件工程师、电子专业学生、创客
- 场景：从一句话需求快速得到可打样的板卡初版与完整生产资料
- 痛点：重复画板、选型耗时、DRC 反复返工、导出资料漏项

## 快速开始

### 环境要求

- Windows 10/11 或 macOS/Linux
- 嘉立创EDA **专业版 4.1.70+**（必须是桌面客户端，浏览器版不支持 CLI）
- Python 3.11+
- 内存 8GB 起，建议 16GB

### 安装步骤

```bash
git clone <repo-url>
cd lceda-agent
python -m venv .venv
.venv\Scripts\activate
pip install -e .
cp .env.example .env
```

### 运行命令

```bash
lceda-agent doctor
lceda-agent probe
lceda-agent spec validate --path tests/cases/t1_555_blinker/spec.yaml
python -m unittest discover -s tests
```

`doctor` 输出客户端路径、版本、CLI 可用性；CLI 可用时附带 `lceda-pro doctor` 原始返回。`probe` 会开启一个隐藏会话，通过 `invoke` 读取编辑器版本与运行模式，结束自动 `session close --destroy`。

## 测试案例

### T1 555 呼吸灯（锂电 + Type-C 充电）

- 运行命令：`lceda-agent spec validate --path tests/cases/t1_555_blinker/spec.yaml`
- 预期结果：校验通过；端到端跑通后原理图/PCB DRC 均为 0，BOM 每行有 `C\d+` 料号，Gerber/BOM/PnP/netlist/sch.png 齐全
- 详见 [run.md](tests/cases/t1_555_blinker/run.md)

T2、T3 在 W5–W7 补充，案例数字以实测结果回填。

## 多模型兼容性矩阵

见 [docs/models.md](docs/models.md)。当前尚未实测，不填写未验证结果。

## 目标验收表

见 [docs/acceptance.md](docs/acceptance.md)。

## 已知限制

见 [docs/limitations.md](docs/limitations.md)。

## 架构说明

```
src/lceda_agent/
├── cli.py        入口：doctor / spec
├── backend.py    CLI 唯一出口：探测、调用、落盘
├── envelope.py   JSON 信封解析与 ok/value 双层校验
├── session.py    会话生命周期
└── spec.py       spec 数据模型与校验
```

后续模块（`planner` / `select` / `sch` / `pcb` / `verify` / `export` / `report` / `llm`）按 W2–W6 排期实现。

## 复现方法

1. 安装 4.1.70+ 专业版客户端并启动
2. `lceda-agent doctor`，确认 `cli_available: true`
3. 按 `tests/cases/<case>/run.md` 执行
4. 每次运行的完整 JSON 证据位于 `runs/<run_id>/`

## 参赛说明

- 赛道：AI Agent 赛道 · 独立 Agent 形态（单项目单赛道）
- 本仓库为赛事期间新建，开发记录连续提交
- 话题：`#嘉立创EDA AI生态热身赛`
