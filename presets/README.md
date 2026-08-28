# 技术栈预设导航

> 起新项目时选技术栈的速查表：推荐脚手架命令 + 需要引用的 `rules/` 规则片段。
> 模板不内置各栈的脚手架文件——脚手架生成交给官方工具（保证最新），模板只负责协作规范和规则片段。

## Web 前端

| 技术栈 | 脚手架命令 | 引入规则片段 |
|---|---|---|
| React + TS | `pnpm create vite my-app --template react-ts` | `typescript-node.md` + `general-frontend.md` + `react-typescript.md` |
| Next.js | `pnpm create next-app my-app --ts` | `typescript-node.md` + `general-frontend.md` + `react-typescript.md` |
| Vue + TS | `pnpm create vite my-app --template vue-ts` | `typescript-node.md` + `general-frontend.md` |

## 后端

| 技术栈 | 脚手架命令 | 引入规则片段 |
|---|---|---|
| Node + TS | 手动 `pnpm init` 或用框架 CLI（nest/express 等） | `typescript-node.md` |
| Python + FastAPI | `uv init` 后加 fastapi 依赖 | `python.md` |
| Java + Spring Boot | Spring Initializr（start.spring.io）或 `sdkman install java` 后手搭 | `java.md` |
| Scala（sbt） | `sbt new scala/scala-seed.g8` 或 `sbt init` | 新建 `rules/scala.md`（照 `rules/README.md` 的格式） |
| Go | `go mod init <module>` | 新建 `rules/go.md`（照 `rules/README.md` 的格式） |

## 移动端

| 技术栈 | 脚手架命令 | 引入规则片段 |
|---|---|---|
| React Native | `pnpm dlx create-expo-app my-app` | `typescript-node.md` + `general-frontend.md` + `react-typescript.md` |
| Flutter | `flutter create my_app` | 新建 `rules/flutter.md` |

## AI / 数据

| 技术栈 | 脚手架命令 | 引入规则片段 |
|---|---|---|
| Python（AI/ML） | `uv init` | `python.md`（含 AI/ML 专项章节） |
| Python（AI 服务/API，FastAPI） | `uv init` 后加 fastapi 依赖 | `python.md`（含 AI/ML 专项章节） |

## 使用步骤

1. 跑对应脚手架命令生成项目骨架（在模板复制出的目录里执行，或生成后把 `src/` 等约定对齐）
2. 将表格中「引入规则片段」列出的文件路径写入 `AGENTS.md` 的「语言特定规范」章节
3. 按实际工具链改写 `scripts/setup.sh` 和 `scripts/check.sh`，确保新项目有唯一的质量检查入口
4. 把最终目录结构说明写进 `docs/ARCHITECTURE.md`
5. 项目稳定后再删除确认不用的语言片段
