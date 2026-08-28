# vibe coding标准流程

## 全流程总览图

```
PRD → Spec → 架构设计 → 任务拆解
   ↓
脚手架 + Lint/Format/TypeCheck + Pre-commit + AI上下文文件
   ↓
┌───────────────────────────────────┐
│  AI Coding 循环                    │
│  生成 → 测试 → 修复 → 通过 → commit到开发分支 │
└───────────────────────────────────┘
   ↓
【触发点】发起 PR / 请求合并到主分支
   ↓  ↓（并行）
自动化Review(Lint/SAST) → AI Review → 人工 PR Review　　CI（lint/type/test/build/安全扫描）
   ↓
approve + CI全绿 → merge 到主分支
   ↓
CD（Staging → 审批 → 灰度/蓝绿 → Production）
   ↓
监控（错误/日志/数据） → 反馈 → 回到 PRD，迭代下一轮
```

## 阶段一：需求与规划

AI 生成代码很快，但"生成错的东西"更快，所以前期投入越多后期返工越少。这个环节必不可少，尤其是中大型项目。

| 产出物                                             | 说明                                                         |
| -------------------------------------------------- | ------------------------------------------------------------ |
| **PRD**（产品需求文档）                            | 面向业务和用户视角<br/>用户是谁、要解决什么问题、核心场景、边界条件。 |
| **User Story / 验收标准**                          | Given-When-Then 格式，方便后续转成测试用例                   |
| **Spec（技术规格）**                               | 把 PRD 翻译成工程师（或 AI）能直接动手实现的技术细节<br>功能规格 + 技术规格：接口定义、业务规则、异常处理、约束 |
| **架构设计 / ADR**（Architecture Decision Record） | 技术选型、模块划分、依赖关系、为什么选 A 不选 B              |
| **任务拆解（Task Breakdown）**                     | 把 Spec 拆成 AI 能一次性理解和实现的小任务（建议单任务 <30 分钟工作量） |

**关键实践**：把 PRD/Spec 写成 AI 能直接消费的结构化md文档，而不是一段模糊描述。

## 阶段二：工程化基座

在写第一行业务代码前，先把"护栏"搭好，这样 AI 生成的代码从第一刻起就受约束。

1. **项目脚手架**：初始化仓库、目录结构、依赖管理（pnpm/uv/poetry 等）
2. **代码规范三件套**：
   - **Lint**：ESLint / Ruff / Biome —— 抓逻辑问题和风格问题
   - **Format**：Prettier / Black / rustfmt —— 统一格式，避免无意义 diff
   - **Type Check**：TypeScript strict 模式 / mypy / pyright —— 让 AI 的"幻觉参数"在编译期暴露

   > 注：这里配置的是**本地/编辑器级别**的检查，服务于阶段二的快速迭代循环。阶段四（Review）会在 CI 里对同一套规则再跑一遍作为强制门槛，并叠加安全扫描——两者互补，不是重复。
3. **Git 规范**：分支策略（trunk-based 或 GitFlow）、commit message 规范（Conventional Commits，方便后续生成 changelog）
4. **Pre-commit Hooks**：husky + lint-staged / pre-commit，本地提交前自动跑 lint/format/type check
5. **AI 上下文文件**：`CLAUDE.md`  / `AGENTS.md`，写清楚：项目架构、编码规范、禁止事项（比如"不要引入新依赖"、"不要修改 migration 文件"）
6. **测试框架搭建**：单元测试（Vitest/Jest/pytest）+ E2E（Playwright/Cypress）的基础骨架先建好

## 阶段 三：AI Coding

AI Coding 循环（生成 → 验证 → 修复）是核心迭代环节，按"小步快跑 + 强制验证"的方式循环：

```
拿一个任务卡片
   ↓
给 AI 完整上下文（Spec片段 + 相关代码 + 规范文件）
   ↓
AI 生成代码（建议先生成测试，再生成实现，即 TDD 风格）
   ↓
本地跑 lint / format / type check（自动化，秒级反馈）
   ↓
跑单元测试
   ↓
失败 → 把报错原样丢回给 AI 修复 → 循环
   ↓
通过 → 人工快速 diff 阅读（哪怕只有30秒）
   ↓
commit+push 到开发分支 / feature 分支（小颗粒度提交，方便回滚）
```

**关键原则**：

- **任务颗粒度要小**：一次让 AI 干一件事，而不是"把整个模块写了"
- **测试先行**：AI 生成测试用例通常比生成实现更可靠，用测试锁住行为边界
- **不要跳过阅读**：即使是 vibe coding，diff 也要扫一眼，尤其是权限、数据库、支付相关代码

- **提交到开发分支**：push 本身通常已经会触发**轻量级的CI**（大多数团队把 CI 配置成对任意分支 push 都生效，至少跑 lint/type check/单元测试，快速反馈）；

- **创建PR**：攒够一个任务/一批 push 后，发起 **PR / 请求合并到主分支**——这个动作会把CI 升级为**完整版**的，同时首次触发阶段四（Review）的执行。

## 阶段 四：Review

> **触发方式**：本阶段由阶段三末尾的 **发起 PR / 请求合并到主分支** 这个动作触发，和阶段五的 CI 是同一个 PR 上并行跑起来的两件事——PR 被 approve 且 CI 全绿，才允许 merge。
>
> **阶段二里本地跑的 Lint/Format/TypeCheck，目的是让 AI 在生成代码后几秒内自纠错，属于"快反馈、可跳过"；这里的自动化静态检查是跑在 CI 环境里、作为 **PR 合并的强制门槛**，且额外叠加了本地通常不做的 SAST 和依赖漏洞扫描。两层检查内容看起来重叠，但保障级别不同——这是纵深防御（defense in depth）的设计，不是重复劳动。

| 层级                           | 工具/方式                                          | 检查内容                                                     |
| ------------------------------ | -------------------------------------------------- | ------------------------------------------------------------ |
| **自动化静态检查（CI，强制）** | Lint / Type Check / SAST（Semgrep, CodeQL）        | 语法、类型、安全漏洞、依赖漏洞（Dependabot/Renovate）        |
| **AI 辅助 Review**             | CodeRabbit / Copilot Review / 用 Claude 做二次审查 | 逻辑一致性、边界条件、是否符合 Spec                          |
| **人工 Code Review（PR）**     | GitHub/GitLab PR 流程                              | 架构合理性、业务逻辑正确性、可维护性、是否有"AI 幻觉"代码（看似合理实则错误） |
| **安全 Review**                | 依赖扫描、Secret 扫描（gitleaks）                  | 密钥泄露、供应链安全                                         |

**建议**：AI Review 放在人工 Review 之前作为第一道过滤，减少人工评审的认知负担，人工重点看"业务是否对"，而不是"格式是否对"（格式交给 lint）。

CI、CD 即：持续集成、持续交付

### CI（每次 push / PR 自动跑）

1. 安装依赖
2. Lint + Format 检查（不自动改，只检查）
3. Type Check
4. 单元测试 + 覆盖率检查
5. 构建（build）
6. 集成测试 / E2E（可在 staging 环境跑）
7. 安全扫描（依赖漏洞、Secret 扫描）

### CD（合并到主分支后）

1. 自动部署到 **Staging** 环境
2. 冒烟测试（Smoke Test）
3. 人工/自动审批 Gate
4. 部署到 **Production**（灰度发布 / 蓝绿部署 / Feature Flag 控制）
5. 部署后自动监控（错误率、延迟是否异常，异常自动回滚）

**工具参考**：GitHub Actions / GitLab CI / CircleCI，配合 Vercel / Railway / AWS 做部署。

---

## 本基座的落地映射

> 本流程在 VibeBase 仓库内的对应实现，接入新项目时按实际技术栈替换工具链命令。

| 流程环节 | 基座实现 |
|---|---|
| 阶段一：PRD / Spec / ADR / 任务拆解 | `docs/PRD.md`、`docs/templates/TEMPLATE.md`、`docs/project/DECISIONS.md`、`docs/project/TASKS.md` |
| 阶段二：Lint / Format / TypeCheck | `vibe lint` / `vibe fmt` / `vibe typecheck`（命令收敛在 `scaffold/languages.py` profile 表） |
| 阶段二：Pre-commit Hooks | `vibe hooks install` 生成原生 git 钩子，提交前自动跑门禁 + lint + 类型检查（`scripts/setup.sh` 自动执行） |
| 阶段二：AI 上下文文件 | `AGENTS.md`（唯一来源）+ `CLAUDE.md` / `.trae/rules/` 入口指向 |
| 阶段二：测试框架 | `tests/`（工具层自带）；业务测试骨架按 `presets/README.md` 选定技术栈后建立 |
| 阶段三：小步提交到开发分支 | 分支策略与提交规范见 `docs/workflow.md`；push 任意分支触发轻量 CI |
| 阶段四：CI 强制门禁 | `.github/workflows/ci.yml`（push/PR 触发：门禁 + lint + 类型检查 + 单测） |
| 阶段四：安全扫描 | CI 中的 gitleaks（Secret 扫描）+ Dependabot（依赖漏洞）；SAST（Semgrep/CodeQL）按需追加 |
| 阶段四：人工 Review 清单 | `.github/pull_request_template.md` |
| 阶段五：CD / 监控 | `docs/deployment.md`（部署项目时填写） |
