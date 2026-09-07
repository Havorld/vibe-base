# Vue + TypeScript 项目规范

> 配合 `typescript-node.md`（语言/工具链）与 `general-frontend.md`（框架无关前端约定）一起使用。

## 组件

- Vue 3 组合式 API（Composition API）+ `<script setup lang="ts">`；不写选项式 API 与 class 风格组件
- 组件文件用 PascalCase（`UserProfile.vue`）；组合函数（composable）用 `useXxx.ts` 命名
- Props 显式定义类型（`defineProps<XxxProps>()`），事件用 `defineEmits` 类型化；避免 `any` 透传
- 单文件组件过大（~300 行）时拆子组件或抽组合函数

## 状态与数据

- 状态就近声明：先用组件内 `ref`/`reactive`，确需跨组件再上提或用 Pinia
- Pinia store 按业务领域拆分（一 feature 一 store），不在组件里散落全局可变状态
- 服务端数据优先用数据请求库（TanStack Query for Vue / vueuse 的 `useFetch` 等）管理缓存与重试
- 派生数据用 `computed`，不手动同步两份状态

## 组合函数与副作用

- 可复用的有状态/含副作用逻辑抽成组合函数（`useXxx`）；纯计算用普通函数
- 事件监听、定时器、订阅必须在 `onUnmounted`（或返回值约定）中清理
- 侦听器（`watch`/`watchEffect`）明确依赖来源，避免隐式依赖导致难追踪的联动

## 样式

- 方案跟随 `general-frontend.md`（全局只一种）；组件私有样式用 `<style scoped>`，避免全局样式污染
- 主题变量统一用 CSS 变量或设计系统 token，不在组件里散落魔法色值

## 测试

- vitest + Vue Test Utils（或 Testing Library for Vue）；测行为（用户视角），不测实现细节
- 组合函数与工具函数补单元测试；关键用户流程补 e2e（playwright）

## 其他约定

- 路由用 vue-router 并集中配置；路由懒加载（`() => import(...)`）
- 避免直接操作 DOM（确需时用 `ref` + `onMounted`），保持框架声明式心智
- `key` 用于列表渲染且保持稳定（不用数组下标做动态列表的 key）
