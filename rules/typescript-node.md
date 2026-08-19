# TypeScript / Node.js 项目规范

## 包管理

- 使用 `pnpm`（除非项目已有其他约定），lockfile 提交进仓库

## 代码规范

- 全程 TypeScript，开启 `strict` 模式，避免 `any`（确实需要时加注释说明原因）
- Lint/format：`eslint` + `prettier`
- 命令：`pnpm lint` / `pnpm format`

## 测试

- 用 `vitest`（或项目既有的 `jest`）
- 命令：`pnpm test`
- 组件/工具函数补单元测试；关键用户流程建议补 e2e（playwright）

## 其他约定

- 异步代码统一用 `async/await`，避免混用回调风格
- 环境变量通过 `.env` + 类型校验（如 `zod` schema）读取，不要裸读 `process.env` 到处传
- 组件/模块导出保持明确的公开 API，内部实现细节不导出
