# TypeScript / Node.js 项目规范

> 前端项目配合 `general-frontend.md`（及框架专属片段）使用；Node 后端项目可单独引用本文件。

## 环境与依赖

- 使用 `pnpm`（除非项目已有其他约定），lockfile（`pnpm-lock.yaml`）提交进仓库
- Node 版本用 `.nvmrc` 或 `package.json` 的 `engines` 字段固定，避免"本地能跑线上不行"
- 运行时统一用 ESM（`"type": "module"`）；CommonJS 与 ESM 混用是常见坑，二选一并全仓库统一

## 项目结构

- 源码放 `src/`，测试放 `tests/`（或与源码同目录 `*.test.ts`），两者结构镜像
- 按业务领域（feature）组织，避免 `utils/`/`helpers/` 大杂烩目录
- 模块导出保持明确的公开 API（`index.ts` 收口），内部实现细节不导出

## 代码规范

- 全程 TypeScript，开启 `strict` 模式；避免 `any`（确实需要时加注释说明原因）
- Lint/format：`eslint` + `prettier`；命令：`pnpm lint` / `pnpm format`
- 异步代码统一用 `async/await`，避免混用回调风格；Promise 不裸 `catch` 后吞错
- 环境变量通过 `.env` + 类型校验（如 `zod` schema）在启动时一次性读取，不要到处裸读 `process.env`；密钥不硬编码
- Node 后端：Controller 只做参数校验与编排，业务逻辑在 Service，数据访问在 Repository；错误统一用错误中间件/全局处理器转译，不散落 `try/catch` 拼响应体

## 测试

- 用 `vitest`（或项目既有的 `jest`）；命令：`pnpm test`
- 工具函数/Service 层补单元测试；关键用户流程建议补 e2e（playwright）
- 修 bug 补回归测试

## 其他约定

- 日志用结构化日志库（`pino` 等），不用 `console.log` 打业务日志（调试输出除外，提交前清理）
- 配置集中管理（启动时校验），不在代码里散落魔法数字
- 时间处理用 `date-fns`/`dayjs` 等，统一时区约定（存储用 UTC），不裸写 `Date` 字符串拼接
