# Vibe Coding 工作流

本文档定义基于本模板项目的标准开发流程，与语言无关。

## 核心理念

- **AI 是结对者，不是外包**：关键决策由人做，AI 执行并反馈
- **规格先行**：写代码前先写清楚"要什么"，避免方向性返工
- **小步快跑**：一次对话一个焦点任务，可验证后再前进
- **状态外化**：项目状态写在文件里，不依赖对话记忆

## 单个功能的四步流程

### 1. 明确需求（Spec）

复制 `docs/templates/TEMPLATE.md` 为 `docs/templates/<功能名>.md`，填写：

- 背景与目标
- 验收标准（可勾选、可验证）
- 约束与方案要点

保持轻量，一页纸以内。写不清楚的地方标注"待定"，与 AI 讨论后补全。
产品级的需求梳理用 `docs/PRD.md`，功能级的用 `docs/templates/`。
同时在 `docs/handoff/feature_list.json` 登记功能条目，作为状态真相源。

### 2. 制定计划（Plan）

让 AI 基于规格列出实现计划：

- 技术选型（新增依赖或有明显取舍的决策记入 `docs/project/DECISIONS.md`）
- 文件改动清单
- 实现顺序与每步的验证方式

计划经用户确认后再动手。任务拆解结果写入 `docs/project/TASKS.md`，并执行 `vibe start <feature_id>` 将功能置为进行中。

### 3. 实现（Implement）

- 多步骤任务用 Todo 跟踪，完成一项标记一项
- 每完成一步保持可运行/可验证，写完优先跑 `vibe test` / `vibe lint` 自证
- 发现规格之外的问题：记录下来；是否修复按影响范围与用户确认，避免任务膨胀

### 4. 收尾（Wrap up）

- 更新 `docs/project/PROJECT_SPEC.md`（状态）与 `docs/project/TASKS.md`（进度）
- 重要取舍沉淀到 `docs/project/DECISIONS.md`；有实质功能变化时同步 `docs/` 对应文档
- 有可复用价值的提示词存入 `docs/prompts/`；可复现且未来仍可能遇到的坑记入 `docs/memory/lessons-learned.md`
- 功能完成：`vibe pass <feature_id> --evidence "验证说明"`（证据必填）
- 一键收尾：`vibe auto-save`（同步交接摘要 + 门禁检查），并在 `docs/handoff/progress.md` 追加会话流水

## 会话开始 / 结束

**开始**：执行 `vibe load-context`，或让 AI 先读 `AGENTS.md`、`docs/project/PROJECT_SPEC.md`、`docs/project/TASKS.md`、`docs/handoff/progress.md` 与本次任务相关的规格。

**结束**：更新 `docs/project/` 下的状态文档与 `docs/handoff/progress.md`，确保下一次会话（或换一个 AI 工具）能无缝接续。

## 何时写决策记录（ADR）

满足任一条即记录：

- 引入新依赖或框架
- 做了有明显取舍的架构选择
- 后来的人可能问"当初为什么这么做"

格式见 `docs/project/DECISIONS.md`。
