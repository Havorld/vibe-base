# Rust 项目规范

## 环境与依赖

- 工具链用 `rustup` 管理，版本固定在 `rust-toolchain.toml` 并提交进仓库
- 依赖在 `Cargo.toml` 声明，`Cargo.lock` 对可执行程序（bin）必须提交；库（lib）按团队约定
- 新增依赖前先评估维护活跃度与体积；能用标准库解决的不引 crate

## 项目结构

- 标准布局：可执行入口 `src/main.rs`（或多个 `src/bin/`），库根 `src/lib.rs`，测试 `tests/`，示例 `examples/`
- workspace 多 crate 项目：根 `Cargo.toml` 用 `[workspace]` 统一管理，共享依赖版本写在 `[workspace.dependencies]`
- 模块按领域拆分（`mod.rs` 或同名目录），避免单文件无限膨胀；公共 API 用 `pub` 显式控制，默认私有

## 代码规范

- Lint 用 `cargo clippy --all-targets -- -D warnings`；格式化用 `cargo fmt --all`（rustfmt），提交前必须格式化
- 错误处理：库用 `thiserror` 定义错误类型，应用层用 `anyhow`；不用 `unwrap()`/`expect()` 处理可能失败的场景（测试与确定不变量除外）
- 避免 `clone()` 滥用解决所有权问题，先考虑借用与生命周期；确实需要克隆时加注释说明原因
- 不写 `unsafe`，除非必要且无法用安全抽象表达；每处 `unsafe` 附注释说明不变量
- 公共项（pub fn / struct / trait）写文档注释（`///`），`cargo doc` 可生成

## 测试

- 用标准测试框架：单元测试与源码同文件（`#[cfg(test)] mod tests`），集成测试放 `tests/` 目录
- 命令：`cargo test`；CI 同时跑 `cargo clippy` 与 `cargo fmt --check`
- 修 bug 补回归测试

## 其他约定

- 日志/追踪用 `tracing`（配合 `tracing-subscriber`），不用 `println!` 打日志
- 配置走环境变量/配置文件（如 `figment`/`config` crate），不硬编码；密钥不入库
- feature flag 谨慎设计：默认功能最小化，可选功能用 `[features]` 显式开启，避免 feature 组合爆炸
