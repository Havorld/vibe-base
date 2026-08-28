# 项目协作规范 — VibeBase

> 本文件是所有 AI 编码工具项目规则的**唯一来源**（source of truth）。
> `.trae/rules/project_rules.md`、`CLAUDE.md` 等工具入口均指向本文件，请先完整阅读。
> 本文件只放**语言无关**的核心协作规范；语言/技术栈特定规范见 `rules/` 目录（按需引入）。

## 项目背景 <!-- 复制模板后首先填写 -->

- **项目名称**：VibeBase
- **项目目录**：vibe-base
- **目标用户**：<!-- 谁会用 -->
- **当前阶段**：<!-- 0-1 探索期 / 已有基础功能迭代 / 生产环境维护 -->
- **技术栈**：<!-- 语言、框架、数据库等；确定后去 rules/ 引入对应语言片段 -->

## 分层设计说明

本模板采用「**核心规则 + 语言插件 + 工具层**」三层结构：

- **核心规则层**（`AGENTS.md` + `docs/`）：与语言无关的协作规范、文档结构、工作流，只需要打磨这一份
- **语言插件层**（`rules/`）：语言/技术栈的编码规范片段，按项目实际技术栈挑选引用，用不到的直接忽略
- **工具层**（`scaffold/`）：语言无关的协作自动化工具（状态流转、交接同步、门禁检查、多语言质量命令）；语言特定逻辑全部收敛在 `scaffold/languages.py`，业务代码写在 `src/`，两者互不依赖

## 沟通规范

- 始终使用中文与用户交流，代码注释同样使用中文
- 回答简洁直接：先给结论或行动，再给必要解释
- 遇到需求模糊、技术方案有多种合理选择时，先提问或列出选项，不要自行假设后闷头做

## 工作流约定

1. **先计划，再动手**。超出"改一行代码"级别的任务，先用简短列表说明打算怎么做、会改哪些文件，经确认后再写代码
2. **增量推进**。一次改动聚焦一个小目标；不把无关的重构和新功能混在一起
3. **改完自证**。优先执行 `vibe check`（门禁）与 `vibe test`；质量命令由 `scaffold/languages.py` 按检测到的技术栈分发；未配置工具链时至少手动验证关键路径，并说明验证范围
4. **保持文档同步**。功能有实质变化时，同步更新 `docs/` 中的对应文档
5. **收尾外化**。阶段性工作完成后更新 `docs/project/PROJECT_SPEC.md` 与 `docs/project/TASKS.md`，重要取舍记入 `docs/project/DECISIONS.md`，并执行 `vibe auto-save` 同步交接摘要

详细流程见 [docs/workflow.md](docs/workflow.md)。

## 代码规范（语言无关部分）

- 命名清晰自解释，避免过度缩写；名称表达意图而非实现
- 函数/模块职责单一，避免一个函数干太多事
- 注释解释"为什么这么做"，不复述代码在做什么
- 错误处理显式，不吞异常、不静默失败
- 修改代码前必须先读相关文件，理解现有实现，不做臆测式修改
- 严格限制改动范围：不主动重构、不添加未要求的功能、不加"顺手优化"
- 避免过早优化和过度设计：先让功能正确跑起来，再谈性能和扩展性

## 语言特定规范

复制模板后，从 `presets/README.md` 选择技术栈，并在这里列出实际启用的规则文件。例如：

```text
本项目遵循：rules/typescript-node.md、rules/general-frontend.md、rules/react-typescript.md
```

规则文件保持独立，不复制进本文件，避免核心规则与技术栈规则出现两份版本。未启用的规则可在项目稳定后删除。

## 文件组织

```
├── AGENTS.md            # 本文件：核心协作规范（唯一来源，语言无关）
├── CLAUDE.md            # Claude Code 入口（指向本文件）
├── .trae/rules/         # Trae 规则入口（指向本文件）
├── rules/               # 语言插件层（python / typescript-node / react-typescript / general-frontend / java…）
├── scaffold/            # 工具层：语言无关的协作自动化（状态/交接/门禁/多语言质量命令）
│   ├── core/            #   领域模型（状态常量）
│   ├── services/        #   状态追踪 / 门禁校验 / 交接写入 / 质量命令
│   ├── languages.py     #   多语言工具链适配层（语言特定逻辑唯一入口）
│   ├── utils/           #   路径定位 / 文件读写
│   └── cli.py           #   vibe 统一命令入口
├── tests/               # scaffold 工具层测试
├── docs/                # 文档层（静态模板 + 项目状态 + 动态交接）
│   ├── PRD / ARCHITECTURE / api / database / deployment / workflow  # 静态产品/技术文档
│   ├── project/         #   项目状态：PROJECT_SPEC / TASKS / DECISIONS / ROADMAP / CHANGELOG
│   ├── handoff/         #   动态交接：feature_list.json（状态真相源）/ progress.md / checklist.md
│   ├── templates/       #   功能级规格模板（一页纸，feature 粒度）
│   ├── prompts/         #   高效提示词沉淀库
│   └── memory/          #   长期沉淀（项目记忆 + 经验教训）
├── presets/             # 技术栈预设导航（脚手架命令 + 规则片段映射）
├── scripts/             # setup.sh / check.sh（委托 vibe CLI）
└── src/                 # 业务代码（由使用者填充，与工具层隔离）
```

## 任务与进度

- 3 步以上的任务用 Todo 工具跟踪进度，完成一项立即标记，不积攒
- 任务拆解与当前进度看 `docs/project/TASKS.md`；开始新任务前先更新该文件
- 功能状态变更只经 `vibe` CLI（`vibe start <feature_id>` / `vibe pass <feature_id> --evidence "..."`），禁止手改 `docs/handoff/feature_list.json`
- 会话开始时先读 `docs/project/PROJECT_SPEC.md`、`docs/project/TASKS.md` 与 `docs/handoff/progress.md`；功能任务再读对应 `docs/templates/` 规格

## Git 约定

- 未经用户明确要求，不执行 commit / push
- commit message 用中文，格式：`<类型>: <做了什么>`，类型取 feat / fix / docs / refactor / chore

## 禁止事项（任何情况下不可违反）

- 不引入未经确认的新依赖/新技术栈（尤其会显著增加复杂度的）
- 不删除或大改"看起来没用但可能有用"的代码，先询问
- 不在没有测试保护的情况下重构核心逻辑
- 不提交或硬编码密钥、凭证（`.env` 不进仓库，也不输出到日志）
- 不执行破坏性命令（`push --force`、`rm -rf`、`reset --hard` 等），除非用户明确要求
