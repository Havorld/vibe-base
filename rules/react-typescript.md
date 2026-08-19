# React + TypeScript 项目规范

> 配合 `typescript-node.md`（语言/工具链）与 `general-frontend.md`（框架无关前端约定）一起使用。

## 组件

- 只用函数组件 + Hooks，不写 class 组件
- 组件文件用 PascalCase（`UserProfile.tsx`）；组件外的工具模块用 camelCase
- 单文件单组件；页面级组件放 `pages/`（或路由约定目录），可复用组件按 feature 归属放置
- Props 显式定义类型（`interface XxxProps`），不透传 `...rest` 到不相关元素
- 组件内逻辑超过 ~80 行或出现 3 个以上 useEffect 时，考虑拆出自定义 Hook

## Hooks

- 严格遵守 Rules of Hooks（不在条件/循环中调用）
- 自定义 Hook 以 `use` 开头，且只放"有状态或含副作用"的逻辑；纯计算用普通函数
- 依赖数组完整；确需跳过依赖时写注释说明原因

## 状态与数据

- 状态就近声明：先用本地 state，确需跨组件再上提或引入全局方案
- 服务端数据优先用数据请求库（TanStack Query 等）管理缓存/重试，不手动存进 state
- 派生状态直接计算，不冗余存储（避免双重数据源）

## 副作用与异步

- 数据获取、订阅、定时器统一收进 useEffect 或自定义 Hook，清理函数必须成对出现
- 请求取消/竞态处理：组件卸载或参数变化时 abort 旧请求

## 样式

- 方案跟随 `general-frontend.md`（全局只一种），推荐 Tailwind 或 CSS Modules
- 条件类名用 clsx/cva 等工具，不用字符串拼接

## 测试

- vitest + Testing Library；测行为（用户视角的交互与渲染结果），不测实现细节
- 关键用户流程补 e2e（playwright）

## 性能

- `memo`/`useMemo`/`useCallback` 只在实测有收益时加，不做默认优化
- 列表渲染稳定 key（不用数组下标）
- 大组件懒加载（`React.lazy` + `Suspense`）
