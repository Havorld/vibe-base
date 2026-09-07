# VibeBase

Vibe Coding 开发基座：一套与语言无关的 AI 协作开发脚手架，内置工作流规范、文档体系与协作自动化工具，支持多语言技术栈接入。

## 它解决什么问题

用 AI 写代码时，最大的问题不是"AI 能不能写"，而是**跨会话的上下文丢失和文档漂移**：

- 新会话开始，AI 不知道项目现状，要从头解释一遍
- 功能做到一半，文档没跟上，下次回来只能靠猜
- 多语言项目各自为政，协作流程无法复用

VibeBase 用**文档 + 规则 + 工具**三层结构解决这些问题：

- **核心规则层**：`AGENTS.md`（唯一来源，语言无关）+ `rules/`（语言插件，按需引用）
- **文档体系**：`docs/project/`（项目状态）、`docs/handoff/`（动态交接）、`docs/templates/`（功能规格）
- **工具层**：`scaffold/`（状态流转、交接同步、门禁检查、多语言质量命令，纯标准库实现）

## 快速开始

```bash
# 1. 克隆到本地，重命名为你的项目
git clone <本仓库> my-project && cd my-project

# 2. 初始化环境（uv 自动引导，无需预装 Python；自动装好 vibe 命令）
./scripts/setup.sh

# 3. 在 AGENTS.md 和 docs/project/PROJECT_SPEC.md 填写项目背景
#    并按实际技术栈配置 pyproject.toml 中 [tool.vibe].language

# 4. 注册第一个功能并启动
vibe start base-xxx

# 5. 开始开发，功能完成时附证据收尾
vibe pass base-xxx --evidence "验证方式与结果"
vibe auto-save
```

## 核心机制

### 分层结构

- **核心规则层**（`AGENTS.md` + `docs/`）：与语言无关的协作规范、文档结构、工作流，只需要打磨这一份
- **语言插件层**（`rules/`）：语言/技术栈的编码规范片段，按项目实际技术栈挑选引用，用不到的直接忽略
- **工具层**（`scaffold/`）：协作自动化；语言特定命令收敛在 `scaffold/languages.py` 的 profile 表，新增语言只需追加配置

> 关于依赖：工具层本身用 Python 3.11+ 实现（纯标准库，零运行时依赖），但接入方**无需预装 Python**——`scripts/setup.sh` 通过 [uv](https://docs.astral.sh/uv/) 引导，自动下载并管理所需的解释器（离线时回退系统已有的 Python 3.11+）。业务项目（Java/TypeScript/Go 等）的日常开发全程使用自己的工具链，Python 仅承载协作状态管理，与 git、pre-commit 等宿主工具同理。

### 交接文档（解决上下文丢失）

| 文档 | 性质 | 作用 |
|---|---|---|
| `docs/project/PROJECT_SPEC.md` | 项目状态快照 | 开工先读，收工更新 |
| `docs/project/TASKS.md` | 任务与进度 | 开始新任务前先更新 |
| `docs/handoff/feature_list.json` | 功能状态真相源 | 唯一状态来源，只经 `vibe` CLI 变更 |
| `docs/handoff/progress.md` | 会话流水 | 记录"发生了什么"，只引用不复制状态 |
| `docs/handoff/checklist.md` | 收尾门禁 | 会话末一次性检查清单 |

### vibe 命令（工具层入口）

| 命令 | 作用 |
|---|---|
| `vibe add <id> --title "..." [--area <区域>] [--priority <数字>]` | 登记新功能（not_started），优先级缺省自动编号 |
| `vibe list` | 总览所有功能及其状态 |
| `vibe start <id>` | 功能置为 in_progress（同区域单活跃约束） |
| `vibe pass <id> --evidence "..."` | 功能置为 passing，证据必填 |
| `vibe status <id> <status>` | 设置状态（blocked / not_started；passing 需走 `vibe pass`） |
| `vibe check` | 执行收尾门禁检查（结构完整性、状态约束） |
| `vibe sync` | 将 Git 摘要同步进 progress.md 交接区块 |
| `vibe load-context` | 输出会话恢复上下文 |
| `vibe auto-save` | 同步交接 + 收尾门禁（会话收尾一键） |
| `vibe setup/lint/fmt/typecheck/test` | 按检测到的技术栈执行对应质量命令 |
| `vibe hooks install` | 安装 git pre-commit 钩子（提交前自动跑门禁 + lint + 类型检查；`setup.sh` 已自动执行） |

技术栈按标记文件自动探测（`pyproject.toml`→python、`package.json`→node、`go.mod`→go、`pom.xml`/`build.gradle`→java），也可在 `pyproject.toml` 的 `[tool.vibe].language` 显式指定。

## 目录结构

```
├── AGENTS.md            # 核心协作规范（唯一来源，语言无关）
├── CLAUDE.md            # Claude Code 入口（指向 AGENTS.md）
├── rules/               # 语言插件层：各语言编码规范片段
├── scaffold/            # 工具层：语言无关协作自动化（详见目录内注释）
├── tests/               # 工具层测试
├── docs/                # 文档层
│   ├── project/         #   项目状态（PROJECT_SPEC / TASKS / DECISIONS / ROADMAP / CHANGELOG）
│   ├── handoff/         #   动态交接（状态真相源 + 会话流水 + 门禁清单）
│   ├── templates/       #   功能级规格模板（一页纸，feature 粒度）
│   ├── prompts/         #   提示词沉淀库
│   ├── memory/          #   长期沉淀（项目记忆 + 经验教训）
│   └── workflow / PRD / ARCHITECTURE / api / database / deployment
├── presets/             # 技术栈预设导航（脚手架命令 + 规则片段映射）
├── scripts/             # setup.sh / check.sh（委托 vibe CLI）
└── src/                 # 业务代码（由使用者填充，与工具层隔离）
```

## 使用约定

- **开始新会话**：让 AI 先读 `AGENTS.md`、`docs/project/PROJECT_SPEC.md`、`docs/project/TASKS.md` 与本次任务相关的规格，或直接执行 `vibe load-context`。
- **新增功能**：复制 `docs/templates/TEMPLATE.md` 为 `docs/templates/<功能名>.md`，用 `vibe add <id> --title "..."` 登记后 `vibe start`。
- **会话收尾**：更新交接文档，执行 `vibe auto-save`。
- **文档纪律**：
  - 只写"下次还需要的信息"，不写过程流水。
  - 功能状态只经 `vibe` CLI 写入 `feature_list.json`，禁止手改。
  - `docs/memory/` 只记录代码和常规文档无法表达、且未来仍有价值的经验。

## 适配新的技术栈

1. 按 `presets/README.md` 选择技术栈，创建对应目录结构并生成 `rules/` 中需要的规则文件
2. 在 `AGENTS.md` 中标注本项目启用的规则文件
3. 如技术栈不在 `scaffold/languages.py` 内置 profile 中，按现有格式追加一条（含 setup/lint/fmt/typecheck/test 命令）
4. 若个别命令与内置默认不符（如用 eslint 直调、gradle 而非 gradlew），在项目 `pyproject.toml` 中声明 `[tool.vibe].language` 并用 `[tool.vibe.commands]` 覆盖，无需改工具层源码

详细流程见 `docs/workflow.md`。
