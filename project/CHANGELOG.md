# 变更日志（CHANGELOG）

> 面向使用者的版本级变更记录，按时间倒序。格式参考 Keep a Changelog。

## [Unreleased]

### Added

- 模板初始化：核心协作规范（AGENTS.md 单一来源 + Trae/Claude 入口）
- 语言插件层 `rules/`（python 含 AI/ML 专项 / typescript-node / react-typescript / general-frontend / java）
- 项目管理文档模板 `project/`（PROJECT_SPEC / TASKS / DECISIONS / ROADMAP / CHANGELOG）
- 技术文档模板 `docs/`（workflow / PRD / ARCHITECTURE / api / database / deployment）
- 经验沉淀 `memory/`、功能规格 `specs/`、提示词库 `prompts/`、技术栈导航 `presets/`
- 通用骨架：`scripts/setup.sh`、`scripts/check.sh`、`.editorconfig`、`.env.example`
- 提示词库使用说明 `prompts/README.md`

### Changed

- 技术栈规则改为在 `AGENTS.md` 中独立引用，不再复制粘贴
- 工具入口文件只指向 `AGENTS.md`，避免与核心规则重复维护
- `scripts/check.sh` 会识别未配置的业务项目，避免无实际检查时误报通过
