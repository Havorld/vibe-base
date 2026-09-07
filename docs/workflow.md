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
同时用 `vibe add <feature_id> --title "..."` 登记功能条目（写入状态真相源 `feature_list.json`），用 `vibe list` 可随时总览全部功能状态。

### 2. 制定计划（Plan）

让 AI 基于规格列出实现计划：

- 技术选型（新增依赖或有明显取舍的决策记入 `docs/project/DECISIONS.md`）
- 文件改动清单
- 实现顺序与每步的验证方式

计划经用户确认后再动手。任务拆解结果写入 `docs/project/TASKS.md`，并执行 `vibe start <feature_id>` 将功能置为进行中。

### 3. 实现（Implement）

- 多步骤任务用 Todo 跟踪，完成一项标记一项
- **测试先行**：让 AI 先生成测试用例再生成实现（TDD 风格）——AI 生成测试通常比生成实现更可靠，用测试锁住行为边界
- 每完成一步保持可运行/可验证，写完优先跑 `vibe lint` / `vibe typecheck` / `vibe test` 自证
- 发现规格之外的问题：记录下来；是否修复按影响范围与用户确认，避免任务膨胀
- **提交节奏**：小颗粒度提交到开发分支（见下方「分支策略」），commit message 用中文 `<类型>: <做了什么>` 格式；pre-commit 钩子会在提交前自动跑门禁 + lint + 类型检查

### 4. 收尾（Wrap up）

- 更新 `docs/project/PROJECT_SPEC.md`（状态）与 `docs/project/TASKS.md`（进度）
- 重要取舍沉淀到 `docs/project/DECISIONS.md`；有实质功能变化时同步 `docs/` 对应文档
- 有可复用价值的提示词存入 `docs/prompts/`；可复现且未来仍可能遇到的坑记入 `docs/memory/lessons-learned.md`
- 功能完成：`vibe pass <feature_id> --evidence "验证说明"`（证据必填）
- 一键收尾：`vibe auto-save`（同步交接摘要 + 门禁检查），并在 `docs/handoff/progress.md` 追加会话流水

## 会话开始 / 结束

**开始**：执行 `vibe load-context`，或让 AI 先读 `AGENTS.md`、`docs/project/PROJECT_SPEC.md`、`docs/project/TASKS.md`、`docs/handoff/progress.md` 与本次任务相关的规格。

**结束**：更新 `docs/project/` 下的状态文档与 `docs/handoff/progress.md`，确保下一次会话（或换一个 AI 工具）能无缝接续。

## 分支策略

默认采用 **trunk-based（主干开发）** 的小团队模式，按项目规模可升级：

| 模式 | 适用场景 | 约定 |
|---|---|---|
| trunk-based | 0-1 探索期、单人/小团队 | 功能分支 `feat/<功能名>` 短命（1-3 天内合回）；`main` 始终可部署 |
| GitFlow | 多版本并行维护 | 长期分支 `main`（发布）+ `develop`（集成）；发布走 `release/*` |

- 开发分支命名：`feat/<功能名>`、`fix/<问题>`、`chore/<事项>`
- push 任意分支触发轻量 CI；发起 PR 触发完整 CI + Review（见下节）
- 合并方式：squash merge（保持主干线性历史，一个功能一个提交）

## Review 与 CI（发起 PR 后）

发起 **PR / 请求合并到主分支** 是流程的触发点：完整 CI 与 Review 并行跑，两者全绿 + approve 才允许 merge。

| 层级 | 基座现状 |
|---|---|
| 自动化静态检查（CI，强制） | `.github/workflows/ci.yml`：门禁 + lint + 类型检查 + 单测；SAST（Semgrep/CodeQL）按需追加 |
| 依赖漏洞 / Secret 扫描 | Dependabot（自动开修复 PR）+ CI 内 gitleaks |
| AI 辅助 Review | 接入 CodeRabbit / Copilot Review 等，作为人工评审前的第一道过滤 |
| 人工 Code Review | 按 `.github/pull_request_template.md` 自查；重点看业务正确性与"AI 幻觉"代码，格式问题交给 lint |

> 本地 pre-commit（快反馈、可跳过）与 CI 门禁（不可绕过）是两层检查：内容重叠但保障级别不同，属于纵深防御设计。

## 何时写决策记录（ADR）

满足任一条即记录：

- 引入新依赖或框架
- 做了有明显取舍的架构选择
- 后来的人可能问"当初为什么这么做"

格式见 `docs/project/DECISIONS.md`。

## 延伸阅读

- `docs/vibe-coding标准流程.md`：完整流程总览（含本基座的落地映射表）
- `docs/deployment.md`：CD 与监控（部署项目时填写）
