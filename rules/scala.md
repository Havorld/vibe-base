# Scala 项目规范

> 本规范面向 sbt 构建的项目；用 Maven/Gradle 构建的 Scala 项目参照 `java.md`，构建命令走对应 profile。

## 环境与依赖

- Scala 版本与 sbt 版本在 `build.sbt` / `project/build.properties` 中固定；`sbt.version` 变更全仓库同步
- 依赖在 `build.sbt` 集中声明（可用 `project/Dependencies.scala` 归拢版本），不散落各子模块
- 锁定语义：使用 `sbt` 自带的依赖解析即可；如引入 `sbt-dependency-lock` 等插件，锁定文件需提交

## 项目结构

- 标准 sbt layout：源码 `src/main/scala`，测试 `src/test/scala`；多模块项目子模块按领域命名
- 包按业务领域组织：`<org>.<app>.<feature>`，避免 `util`/`common` 大杂烩包
- 函数式代码（ZIO / Cats Effect 等）：IO 类型只在应用边界出现（main 入口），领域层保持纯函数与不可变数据

## 代码规范

- Lint 用 `sbt scalastyle`（或 scalafix）；格式化用 `sbt scalafmt`（`.scalafmt.conf` 提交进仓库），提交前必须格式化
- 优先用不可变结构：`val` 优于 `var`，集合用 `List`/`Vector`/`Map` 不可变版本；副作用函数返回 `IO`/`Future` 而非直接执行
- 避免 `null`：用 `Option` 表达可缺失值，用 `Either`/`Try` 表达可能失败；不 `get` 裸拆 `Option`
- 隐式（`implicit` / Scala 3 的 `given`）谨慎使用：只用于类型类派生与依赖注入场景，不用隐式做隐式转换
- 异常不做常规流程控制；错误用 `Either[Error, A]` 或错误类型建模

## 测试

- 用 ScalaTest 或 munit；命令：`sbt test`
- 分层：领域层单元测试为主；涉及外部依赖的用 trait 抽象后 mock
- 修 bug 补回归测试

## 其他约定

- 日志用 SLF4J 系（如 `scala-logging`），不用 `println`；异常堆栈作为最后参数传入
- 配置走 `application.conf`（Lightbend Config）+ 环境变量覆盖，密钥不硬编码
- Scala 2 与 Scala 3 的选型在 `docs/project/DECISIONS.md` 记录；同一仓库不混用大版本
