# Flutter 项目规范

> 工具链层暂未内置 Flutter profile，质量命令先用原生命令（见下），或在 `pyproject.toml` 的 `[tool.vibe.commands]` 覆盖。

## 环境与依赖

- Flutter/Dart 版本在 `pubspec.yaml` 的 `environment` 中声明；团队统一用 `fvm` 或 CI 镜像固定版本
- 依赖锁定文件 `pubspec.lock` 提交进仓库；新增依赖前先评估维护活跃度
- 平台相关配置（`android/`、`ios/`）改动需说明影响面；原生代码不随手改

## 项目结构

- 采用 feature-first 结构：`lib/features/<feature>/`（页面/组件/逻辑按 feature 聚合），共享代码放 `lib/core/` 或 `lib/shared/`
- 一个文件一个 Widget 类；状态、模型、服务分层放置，避免 `utils/` 大杂烩
- 路由集中管理（go_router 等），不在组件里散落 `Navigator.push` 字符串路径

## 代码规范

- Lint/format：`flutter analyze` + `dart format .`；`analysis_options.yaml` 提交进仓库，启用 `flutter_lints`
- 全程空安全（sound null safety）；避免 `!` 强解包，优先用 `??`、`?.` 或模式匹配
- 状态管理全仓库统一一种方案（Riverpod / Bloc 等），不混用；简单局部状态用 `StatefulWidget` 即可
- Widget 只做展示与编排，业务逻辑放状态管理层；`build()` 方法里不写副作用
- 异步统一用 `Future`/`Stream`，配合状态管理层处理加载/错误态；不吞异常

## 测试

- 用 `flutter_test`；命令：`flutter test`
- 分层：Widget 测试覆盖关键组件；状态管理层（Cubit/Bloc/Notifier）补单元测试；关键流程补集成测试（`integration_test/`）
- 修 bug 补回归测试

## 其他约定

- 配置走 `--dart-define` / 环境配置文件区分（dev/prod），密钥不硬编码、不进仓库
- 日志用统一日志封装（`developer.log` 或日志库），不用 `print` 打业务日志
- 图片等资源放 `assets/` 并在 `pubspec.yaml` 声明；大资源考虑远程加载
