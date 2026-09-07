# Go 项目规范

## 环境与依赖

- Go 版本在 `go.mod` 的 `go` 指令中声明，升级需全仓库同步；`go.sum` 必须提交进仓库
- 依赖用 `go get <module>@<version>` 显式加版本，避免 `go get -u` 一把梭式升级
- 标准库优先：能用标准库解决的不引第三方依赖

## 项目结构

- 遵循标准布局：可执行入口 `cmd/<binary>/`，可复用库 `internal/`（不对外）或 `pkg/`
- 包名小写单词，不用下划线/驼峰；包按领域而非类型组织，避免 `utils`/`common` 大杂烩包
- `internal/` 下的代码只允许本仓库引用；对外 API 包保持小而稳定，改动需谨慎（语义化导入版本）

## 代码规范

- Lint 用 `golangci-lint run`；格式化用 `gofmt`（或 `goimports`），提交前必须格式化
- 错误处理显式：`if err != nil` 逐一处理，不吞错；错误向上传递时用 `fmt.Errorf("...: %w", err)` 包装上下文
- 不用 `panic` 做常规流程控制；`recover` 仅限守护 goroutine 崩溃
- 并发代码遵循 "Don't communicate by sharing memory, share memory by communicating"；goroutine 必须可退出（传 `context.Context`），不留泄漏
- 接口定义在使用方，保持小接口（1-3 个方法）；不为想象中的扩展提前抽接口

## 测试

- 用标准 `testing` 包；命令：`go test ./...`
- 表驱动测试（table-driven）为主；测试文件与源码同包（`_test.go` 后缀）
- 需要外部依赖（数据库等）的测试用构建标签或跳过条件隔离，保证 `go test ./...` 在干净环境可跑
- 修 bug 补回归测试

## 其他约定

- 日志用 `slog`（Go 1.21+）或团队统一日志库，不用 `fmt.Println` 打日志
- 配置走环境变量/配置文件，不硬编码；密钥不入库
- `context.Context` 作为函数第一个参数传递（`ctx context.Context`），不存入 struct 字段
