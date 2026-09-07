# Java 项目规范

## 环境与依赖

- JDK 21 LTS（新项目默认；维护中的老项目按实际版本，写进本行）
- 构建工具：Maven（`pom.xml`）或 Gradle（`build.gradle.kts`），二选一并全仓库统一
- 依赖通过 BOM/`dependencyManagement` 管理版本，不散落各处；lock 语义文件（如 `gradle.lockfile`）提交进仓库

## 项目结构

- 标准 Maven/Gradle layout：源码 `src/main/java`，测试 `src/test/java`
- 包按业务领域（feature）组织：`com.<org>.<app>.<feature>`，避免 `utils`/`helpers` 大杂烩包
- Spring Boot 项目：Controller 只做参数校验与编排，业务逻辑在 Service，数据访问在 Repository；跨层直接引用 Entity 是坏味道

## 代码规范

- Lint：Checkstyle 做约束检查（`mvn checkstyle:check`）；格式化用 Spotless（统一接 google-java-format 或 palantir 格式），CI 里跑 `mvn spotless:check`
- Lombok 允许用于样板代码（`@Data` 慎用，对外 DTO 不用 `@Data` 避免暴露 setter）
- Optional 用于返回值，不用于字段/参数；不忽略返回的 Optional
- 不吞异常：捕获后要么处理、要么转译为业务异常抛出；禁止空 catch 块
- 资源（流/连接）用 try-with-resources

## 测试

- JUnit 5 + AssertJ + Mockito；命令：`mvn test`（Gradle：`./gradlew test`）
- 分层：Service 层单元测试为主；Controller 层用 `@WebMvcTest` 切片测试；关键链路补一个集成测试（`@SpringBootTest`）
- 修 bug 补回归测试

## 其他约定

- 日志用 SLF4J 接口（Lombok `@Slf4j`），不用 `System.out.println`；异常堆栈作为最后一个参数传入而非字符串拼接
- 配置走 `application.yml` + 环境变量覆盖（Spring 的 profile 机制），密钥不硬编码
- 记录 API 用 Java 17+（`record` 定义不可变 DTO）；避免到处建 getter/setter 类
