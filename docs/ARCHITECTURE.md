# 架构文档（ARCHITECTURE）

> 描述系统当前的真实架构。技术选型的取舍过程记在 `docs/project/DECISIONS.md`，这里只放结果。

## 技术栈概览

| 层 | 技术选型 | 备注 |
|---|---|---|
| 工具层 | Python 3.11+（纯标准库） | `scaffold/`，无运行时依赖 |
| 运行环境引导 | uv | `setup.sh` 自动安装，接入方对 Python 无感知；离线回退系统 Python |
| 语言适配 | `scaffold/languages.py` profile 表 | 内置 python / node / java / gradle / go / scala；项目可在 `[tool.vibe.commands]` 覆盖个别命令 |
| 文档层 | Markdown + JSON | `docs/`，feature_list.json 为状态真相源 |
| 业务代码 | 由接入项目决定 | `src/`，与工具层隔离 |

## 系统结构

三层结构：核心规则层（语言无关）→ 语言插件层（`rules/`）→ 工具层（`scaffold/`）。

工具层内部单向依赖：`cli → services → core/utils`，语言特定逻辑唯一入口为 `languages.py`。

```
scaffold/
├── core/          领域模型（功能状态常量）
├── services/      状态追踪 / 门禁 / 交接写入 / Git 采集 / 质量命令
├── languages.py   多语言工具链适配（新增语言只加 profile）
├── utils/         路径定位 / 文件读写
└── cli.py         vibe 统一入口
```

## 目录结构说明

```
AGENTS.md            核心协作规范（唯一来源）
rules/               语言插件层（编码规范片段，按需引用）
scaffold/ + tests/   工具层及其测试
docs/project/        项目状态（PROJECT_SPEC / TASKS / DECISIONS / ROADMAP / CHANGELOG）
docs/handoff/        动态交接（状态真相源 + 会话流水 + 门禁清单）
docs/templates/      功能级规格模板
docs/prompts/ docs/memory/  提示词沉淀 / 长期经验
presets/ scripts/ src/      技术栈导航 / 环境脚本 / 业务代码
```

## 已知限制 / 技术债

<!-- 明知不完美但先这样做的地方，标记出来，避免遗忘 -->

-
