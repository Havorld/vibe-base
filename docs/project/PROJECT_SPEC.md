# 项目规格与状态（PROJECT_SPEC）

> 用途：AI 助手每次会话开始先读这里恢复上下文；阶段性工作完成后更新「当前状态」。
> 复制模板起新项目后，首先填写「项目背景」。

## 项目背景 <!-- TODO：复制模板后填写 -->

- **项目是什么**：面向多语言的 Vibe Coding 基座（本项目即基座本身）：语言无关核心规则 + 语言插件 + 协作自动化工具层
- **目标用户**：以 AI 结对编程为主要开发方式的开发者
- **当前阶段**：基座建设期（工具层已落地）
- **技术栈**：工具层 Python 3.11+（纯标准库，经 uv 引导，接入方对 Python 无感知）；业务技术栈由接入项目决定（`[tool.vibe].language` 声明或自动探测）

## 核心目标

- 沉淀一套跨语言可复用的 AI 协作方法论（怎么交代上下文、怎么拆任务、怎么验证 AI 输出）
- 新项目复制即用：填背景 → 选语言片段 → `vibe start` 开始第一个功能
- 协作流程工具化：状态流转、交接同步、门禁检查由 `vibe` CLI 保证一致性

## 当前状态

- [x] 模板初始化（核心规则、文档结构、工作流）
- [x] 分层重构：核心规则层 + 语言插件层（rules/）+ 工具层（scaffold/）
- [x] 文档体系统一归入 `docs/`（project / handoff / templates / prompts / memory + 静态技术文档）
- [x] 协作自动化工具层 `scaffold/`（状态/交接/门禁/多语言质量命令）+ 测试 50 用例（覆盖 90%）
- [x] 动态交接三件套 `docs/handoff/`（feature_list.json / progress.md / checklist.md）
- [x] 基座可用性优化（单一规则入口、技术栈独立引用、初始化与质量检查边界）
- [x] 基座健壮性与一致性优化（数据损坏防护、`uv sync` 依赖闭环、门禁清单单一来源、CI 显式 vibe test）
- [x] CLI 状态总览与登记闭环（`vibe list` / `vibe add` / `vibe --version`，测试 58 用例覆盖 90%）

## 进行中

- 根据真实项目补充对应技术栈的 `scripts/setup.sh` 与 `scripts/check.sh` 命令

## 下一步

- 按实际业务技术栈填充 `src/` 并配置 `[tool.vibe].language`

## 已完成

- 2026-09-07：CLI 状态总览与登记闭环——新增 `vibe list`（全功能状态总览）与 `vibe add`（CLI 登记，闭环"状态只经 CLI 变更"原则）、`vibe --version`；测试 50→58 用例（覆盖率 90%）；修正 CHANGELOG 用例数/覆盖率与 rust profile 漏记的文档漂移
- 2026-09-07：基座健壮性与一致性优化——数据损坏防护（门禁/状态服务对损坏 JSON、缺失 id 鲁棒）、progress 锚点错乱保护、`uv sync` 依赖闭环（[dependency-groups] + [build-system]）、门禁必需文件清单单一来源、Kotlin typecheck 覆盖、CI 显式 `vibe test`；测试 37→50 用例
- 2026-08-27：多语言分包优化——新增 `scaffold/` 工具层与 `tests/`，文档层整合进 `docs/`，新增交接三件套
- 2026-08-19：模板初始化，建立规则体系（AGENTS.md 单一来源 + 工具入口）
- 2026-08-19：按「通用核心层 + 语言插件层」重构，吸收 project/docs/memory 文档分层
- 2026-08-19：优化模板启动路径、规则引用方式和质量检查入口
