# Vibe Coding 模板

通用 AI 结对编程（Vibe Coding）项目基座，采用「**通用核心层 + 语言插件层**」结构：

- **核心层**（根目录 + `project/` + `docs/` + `memory/`）：与语言无关的协作规范、文档结构、工作流，只需要打磨这一份
- **插件层**（`rules/`）：语言/技术栈特定规范片段，新项目按需挑选合并，加新语言只需加一个片段

## 目录结构

```
├── AGENTS.md            # 核心协作规范（唯一来源，语言无关，最该打磨的文件）
├── CLAUDE.md            # Claude Code 入口（指向 AGENTS.md）
├── .trae/rules/         # Trae 规则入口（指向 AGENTS.md）
├── rules/               # 语言插件层：python / typescript-node / general-frontend
├── project/             # 项目管理文档
│   ├── PROJECT_SPEC.md  #   项目规格 + 状态快照（开工先读，收工更新）
│   ├── TASKS.md         #   任务拆解与进度
│   ├── DECISIONS.md     #   技术决策记录（ADR）
│   ├── ROADMAP.md       #   里程碑路线
│   └── CHANGELOG.md     #   变更日志
├── docs/                # 产品/技术文档模板
│   ├── workflow.md      #   Vibe Coding 工作流详解
│   ├── PRD.md           #   产品需求文档（产品级）
│   ├── ARCHITECTURE.md  #   架构文档
│   ├── api.md / database.md / deployment.md  # 按需填写
├── memory/              # 长期沉淀：project-memory（项目记忆）+ lessons-learned（踩坑）
├── specs/               # 功能级规格模板（一页纸，feature 粒度）
├── prompts/             # 高效提示词沉淀库
├── presets/             # 技术栈预设导航（脚手架命令 + 规则片段映射）
├── scripts/             # setup.sh（初始化）/ check.sh（lint+test 入口）
├── src/                 # 源代码
├── .editorconfig / .env.example / .gitignore
```

## 快速开始（复制为新项目）

1. 复制本目录到新项目位置（不复制 `.git/`），`git init`
2. 填写 `AGENTS.md` 顶部「项目背景」TODO 区
3. 填写 `project/PROJECT_SPEC.md` 的项目背景与当前状态
4. 确定技术栈：查 `presets/README.md` 选脚手架命令，把对应 `rules/` 片段合并进 `AGENTS.md`「语言特定规范」，删掉用不到的片段
5. `cp .env.example .env` 填入真实配置（按需改写 `scripts/setup.sh` 后运行）
6. 开始第一个功能：复制 `specs/TEMPLATE.md` → 填写 → 让 AI 读 `AGENTS.md` + `project/` → 按 [docs/workflow.md](docs/workflow.md) 四步走

## 规则体系说明

采用**单一来源**设计，避免多处维护不一致：

- `AGENTS.md`：唯一完整版核心规范（语言无关）
- `.trae/rules/project_rules.md`：Trae 自动加载的入口，指向 `AGENTS.md`
- `CLAUDE.md`：Claude Code 自动读取的入口，指向 `AGENTS.md`
- `rules/*.md`：语言插件，按技术栈选择性合并

更换或新增 AI 工具时，只需为其创建一个指向 `AGENTS.md` 的入口文件。

## 核心理念

- **先计划再动手**：避免 AI"自信地写错"，大任务先出计划、经确认再实现
- **规格先行**：先写清楚"要什么"再写代码，避免方向性返工
- **小步快跑 + 改完自证**：一次改动一个小目标，写完跑测试/lint 自己验证
- **状态外化**：进度写在 `project/` 里，换会话、换工具都能无缝接续
- **经验沉淀**：踩坑记 `memory/lessons-learned.md`，取舍记 `project/DECISIONS.md`

## 为什么这样设计

Vibe coding 真正决定效率的是"怎么跟 AI 协作"——上下文怎么给、任务怎么拆、怎么验证 AI 输出、规范怎么维护——这些和语言基本无关，做成稳定核心层反复打磨；语言/工具链差异做成可插拔片段，避免为每种语言维护一份几乎重复的完整模板。
