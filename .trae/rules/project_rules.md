# Trae 项目规则

本项目的完整规则以项目根目录的 `AGENTS.md` 为唯一来源，请先完整阅读并遵循。

以下是 Trae 环境下的补充约定：

## 交互约定

- 使用中文交流，简洁直接
- 复杂任务（3 步以上）先创建 Todo 列表再动手，完成一项立即标记
- 读文件用 Read，改文件用 Edit，不用 shell 命令做文件操作

## 每次会话开始时

1. 先读 `project/PROJECT_SPEC.md` 了解项目背景与当前状态
2. 查看 `project/TASKS.md` 了解任务进度；涉及具体功能时检查 `specs/` 下是否有对应规格
3. 语言/技术栈规范遵循 `rules/<对应语言>.md`

## 每次会话结束前

- 完成阶段性工作时，更新 `project/PROJECT_SPEC.md`（状态）与 `project/TASKS.md`（进度）
- 重要技术取舍记入 `project/DECISIONS.md`
