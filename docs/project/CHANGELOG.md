# 变更日志（CHANGELOG）

> 面向使用者的版本级变更记录，按时间倒序。格式参考 Keep a Changelog。

## [Unreleased]

### Added

- `vibe add <id> --title "..." [--area] [--priority]`：通过 CLI 登记新功能，「登记→流转」全程走 CLI，闭环单一来源原则
- `vibe list`：总览所有功能及其状态（中大型项目多功能跟踪）
- `vibe --version`：输出版本号
- `rust` 语言 profile（`rules/rust.md` + `scaffold/languages.py`）
- 模板初始化：核心协作规范（AGENTS.md 单一来源 + Trae/Claude 入口）
- 语言插件层 `rules/`（python 含 AI/ML 专项 / typescript-node / react-typescript / general-frontend / java）
- 项目管理文档模板（PROJECT_SPEC / TASKS / DECISIONS / ROADMAP / CHANGELOG，现位于 `docs/project/`）
- 技术文档模板 `docs/`（workflow / PRD / ARCHITECTURE / api / database / deployment）
- 经验沉淀、功能规格、提示词库、技术栈导航（现位于 `docs/memory/`、`docs/templates/`、`docs/prompts/`、`presets/`）
- 通用骨架：`scripts/setup.sh`、`scripts/check.sh`、`.editorconfig`、`.env.example`
- 提示词库使用说明 `docs/prompts/README.md`
- 协作自动化工具层 `scaffold/`（纯标准库）：状态流转、交接同步、门禁检查、多语言质量命令，`vibe` 统一入口
- 多语言工具链适配层 `scaffold/languages.py`（内置 python / node / java / gradle / go / scala profile）
- `tests/` 测试套件（58 用例，覆盖率 90%）与 `pyproject.toml`（`[tool.vibe].language` 声明 + pytest/ruff 配置）
- 动态交接三件套 `docs/handoff/`：`feature_list.json`（状态真相源）/ `progress.md`（会话流水）/ `checklist.md`（收尾门禁）

### Changed

- 技术栈规则改为在 `AGENTS.md` 中独立引用，不再复制粘贴
- 工具入口文件只指向 `AGENTS.md`，避免与核心规则重复维护
- `scripts/check.sh` 会识别未配置的业务项目，避免无实际检查时误报通过
- 文档层整合：`project/` → `docs/project/`、`memory/` → `docs/memory/`、`prompts/` → `docs/prompts/`、`specs/` → `docs/templates/`
- `scripts/setup.sh` / `check.sh` 改为委托 `vibe` CLI；AGENTS / README / workflow / ARCHITECTURE 全量同步新路径与工具用法
- `scripts/setup.sh` 改为 uv 引导：自动安装 uv 并管理 Python 解释器，接入方对 Python 前置依赖无感知（离线回退系统 Python 3.11+）
- `languages.py` 拆分 Gradle 构建为独立 profile（原先 `build.gradle` 命中 java profile 会误用 mvn 命令）；新增 scala profile（sbt 生态）；支持 `[tool.vibe.commands]` 在项目侧覆盖个别命令
