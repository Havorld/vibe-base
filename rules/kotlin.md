# Kotlin 项目规范

> 面向 Gradle 构建的 JVM 项目（工具链走 `gradle` profile）；用 Maven 构建时构建命令参照 `java.md` 的 mvn 约定。

## 环境与依赖

- Kotlin 版本在 `build.gradle.kts` 中固定；Gradle 用 Kotlin DSL（`.kts`），全仓库统一
- 依赖版本集中在 `gradle/libs.versions.toml`（version catalog），不散落各模块
- JVM 目标版本与 JDK 版本在构建文件中声明一致

## 项目结构

- 标准 Gradle layout：源码 `src/main/kotlin`，测试 `src/test/kotlin`
- 包按业务领域组织：`<org>.<app>.<feature>`，避免 `util`/`common` 大杂烩包
- 服务端（Spring Boot / Ktor）：Controller 只做参数校验与编排，业务逻辑在 Service，数据访问在 Repository

## 代码规范

- Lint 用 `ktlint`（或 detekt 做静态分析）；格式化统一风格后提交前必跑
- 优先不可变：`val` 优于 `var`，集合优先 `listOf`/`mapOf` 不可变版本
- 空安全用类型系统表达：不用 `!!` 强解包（确需时加注释说明不变量），用 `?.`、`?:`、`requireNotNull`
- 数据类用 `data class`；密封类/接口（`sealed`）建模受限状态与错误，不用裸字符串/枚举+字段凑
- 协程：结构化并发优先（`coroutineScope`/`supervisorScope`），不裸启 `GlobalScope.launch`；挂起函数不吞异常
- 异常不做常规流程控制：可失败操作用 `Result` 或错误类型返回

## 测试

- 用 JUnit 5 + kotlin.test 断言（或 AssertJ）；命令：`./gradlew test`
- 协程测试用 `kotlinx-coroutines-test`（`runTest`）；挂起逻辑不用 `Thread.sleep` 等待
- 修 bug 补回归测试

## 其他约定

- 日志用 SLF4J（如 `kotlin-logging`），不用 `println`；异常堆栈作为最后参数传入
- 配置走 `application.yml` + 环境变量覆盖，密钥不硬编码
- 空安全互操作：调用 Java 库时对平台类型显式标注可空性，避免把 NPE 埋进 Kotlin 代码
