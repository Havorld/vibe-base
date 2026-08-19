# VibeBase

面向 AI 结对编程（Vibe Coding）的通用项目基座。复制本仓库后，完成一次项目配置即可开始开发。

## 五分钟启动

1. 复制本目录到新项目位置（不复制 `.git/`），然后执行 `git init`。
2. 在 `AGENTS.md` 和 `project/PROJECT_SPEC.md` 填写项目背景。
3. 在 `presets/README.md` 选择技术栈，将选中的规则文件路径写入 `AGENTS.md` 的「语言特定规范」章节；规则文件无需复制粘贴。
4. 使用官方 CLI 生成业务项目骨架，并将真实目录结构写入 `docs/ARCHITECTURE.md`。
5. 按实际技术栈改写 `scripts/setup.sh` 与 `scripts/check.sh`，复制 `.env.example` 为 `.env` 后填写本地配置。
6. 创建第一个 `specs/<功能名>.md`，按 `docs/workflow.md` 开始开发。

首次配置完成后，先执行 `scripts/setup.sh`，再执行 `scripts/check.sh` 验证质量入口可用。

## 设计原则

- **核心层**（根目录 + `project/` + `docs/` + `memory/`）：与语言无关的协作规范、文档结构、工作流，只需要打磨这一份
- **插件层**（`rules/`）：语言/技术栈特定规范片段，按需引用；加新语言只需新增一个片段
- **官方脚手架优先**：业务代码骨架由对应生态的官方 CLI 生成，VibeBase 只管理协作与质量约定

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

## 规则体系说明

采用**单一来源**设计，避免多处维护不一致：

- `AGENTS.md`：唯一完整版核心规范（语言无关）
- `.trae/rules/project_rules.md`：Trae 自动加载的入口，指向 `AGENTS.md`
- `CLAUDE.md`：Claude Code 自动读取的入口，指向 `AGENTS.md`
- `rules/*.md`：语言插件，按技术栈选择性引用

更换或新增 AI 工具时，只需为其创建一个指向 `AGENTS.md` 的最小入口文件，不要复制规则内容。

## 使用边界

- `project/` 记录当前项目状态与决策，不存放功能实现细节。
- `docs/` 只保留实际会使用的产品和技术文档；不适用的模板可以删除。
- `specs/` 存放功能级规格；小于一行的改动不必单独建规格。
- `memory/` 只记录代码和常规文档无法表达、且未来仍有价值的经验。
