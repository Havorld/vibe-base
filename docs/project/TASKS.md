# 任务拆解与进度

> 开始新任务前先在这里拆解、更新状态；AI 协作时可直接引用此文件了解当前进展。

> 只记录当前可执行的工作。每项任务包含目标、验收方式和阻塞项；完成后移入「已完成」。

## 进行中

- （无）

## 待办（按优先级）

- [ ] 按实际业务技术栈填充 `src/` 并配置 `[tool.vibe].language`

## 已完成

- [x] CLI 状态总览与登记闭环 — 新增 `vibe list`（全功能状态总览）、`vibe add`（CLI 登记，闭环"状态只经 CLI 变更"原则）、`vibe --version`；测试 50→58 用例、覆盖率 90%，lint/mypy 全绿；同步修正 CHANGELOG 用例数与 rust profile 漏记的文档漂移。
- [x] 基座健壮性与一致性优化 — 修复 progress 锚点错乱丢数据、门禁对损坏 JSON/缺失 id 崩溃、子目录执行含路径命令误报 127；堵住 status 直接设 passing 的证据旁路；`uv sync` 闭环（补 [dependency-groups] + [build-system]，vibe setup 即装齐 pytest/mypy/ruff）；必需文件清单下沉 gate_checker 单一来源；非法 language 显式告警；Gradle typecheck 改 classes 覆盖 Kotlin；测试 37→50 用例、覆盖率 90%。
- [x] 优化 Vibe Coding 通用基座 — 统一规则入口，明确技术栈配置路径，补齐模板质量检查和提示词库说明。
- [x] 多语言分包优化 — 新增 `scaffold/` 工具层（状态/交接/门禁/多语言质量命令）与 `tests/`（29 用例）；文档层整合进 `docs/`（project/handoff/templates/prompts/memory）；新增交接三件套与 `vibe` CLI。
- [x] 多语言适配增强 — 拆分 `gradle` profile、新增 `scala` profile、支持 `[tool.vibe.commands]` 项目侧命令覆盖；测试增至 34 用例并全量通过。
- [x] 按 vibe coding 标准流程补齐基座能力 — 各语言 profile 增加 `typecheck`（`vibe typecheck`）；新增零依赖 `vibe hooks install`（pre-commit 自动跑门禁 + lint + 类型检查）；`setup.sh` 自动装 mypy 与钩子；新增 CI（`.github/workflows/ci.yml`）+ Dependabot + gitleaks Secret 扫描 + PR 模板；`vibe coding标准流程.md` 移入 `docs/` 并补落地映射；`workflow.md` 补分支策略/测试先行/Review，`deployment.md` 补 CD/监控；测试增至 37 用例、覆盖率 87%、mypy 全绿。

## 阻塞 / 待决策

<!-- 需要用户输入或外部依赖才能继续的事项 -->

-
