# 语言/技术栈规则片段

这里放与具体语言/技术栈绑定的规范片段，与核心协作规范（根目录 `AGENTS.md`）分开维护，按项目实际用到的技术栈自由组合。

## 用法

新项目确定技术栈后：

1. 打开对应的语言文件（比如 `python.md`）
2. 在 `AGENTS.md` 的「语言特定规范」章节列出要遵循的文件（例如 `rules/python.md`）
3. 规则文件保持独立；项目稳定后再删除确定不会使用的片段

混合技术栈项目（如前端 TS + 后端 Python）可以同时引用多个片段。

## 现有片段清单

| 文件 | 适用栈 | 常见组合 |
|---|---|---|
| `typescript-node.md` | TypeScript / Node（前后端通用） | 前端与下两行组合；Node 后端单独引用 |
| `general-frontend.md` | 框架无关的前端通用约定 | 与框架专属片段组合 |
| `react-typescript.md` | React + TS | + `typescript-node.md` + `general-frontend.md` |
| `vue-typescript.md` | Vue 3 + TS | + `typescript-node.md` + `general-frontend.md` |
| `python.md` | Python（含 AI/ML 专项） | 单独引用 |
| `java.md` | Java（Maven / Gradle） | 单独引用 |
| `kotlin.md` | Kotlin（Gradle 构建） | Maven 构建另参 `java.md` |
| `scala.md` | Scala（sbt 构建） | Maven/Gradle 构建参照 `java.md` |
| `go.md` | Go | 单独引用 |
| `rust.md` | Rust | 单独引用 |
| `flutter.md` | Flutter/Dart | 单独引用（工具链暂未内置，走原生命令） |

各栈脚手架命令与引用方式见 `presets/README.md`。

## 如何新增一个语言片段

复制任意一个现有文件作为起点，按同样的结构补充：

- 项目结构/命名惯例
- 依赖管理方式
- lint / format 工具与命令
- 测试框架与命令
- 该语言常见的坑或团队约定

保持每个文件简短聚焦（一页以内），只放"项目/团队层面的约定"，通用最佳实践交给 AI 自身知识即可。
