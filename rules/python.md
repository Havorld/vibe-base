# Python 项目规范

## 环境与依赖

- 使用 `uv` 管理虚拟环境和依赖（或按项目实际改为 poetry / pip-tools）
- 依赖锁定文件（`uv.lock` 等）必须提交进仓库，不允许"能跑就行"式随意加依赖
- AI 项目依赖常含大型二进制包（torch 等），训练/推理与 API 服务的依赖尽量分环境，避免服务镜像背上全套训练依赖

## 项目结构

- 采用 `src/` layout：`src/<package_name>/`，测试放 `tests/`，与源码目录镜像结构
- 模型/数据/产物目录显式约定（如 `artifacts/`、`data/`），并进 `.gitignore`，不入库
- 实验代码与可复用代码分离：Notebook/脚本只做探索，进入正轨的逻辑抽成 `src/` 包；不要让 Notebook 变成"事实上的生产代码"
- Notebook 提交前清理输出（cell outputs、大对象 print），仓库不放 `.ipynb_checkpoints/`

## 代码规范

- 强制类型标注（type hints），公共函数/方法必须有类型签名
- Lint/format 用 `ruff`（同时覆盖 lint 和 format），类型检查用 `mypy`
- 命令：`vibe lint` / `vibe fmt` / `vibe typecheck`（默认作用域整个仓库；需要缩小范围或实际工具链不同时，在 `pyproject.toml` 的 `[tool.vibe.commands]` 覆盖）
- 配置和密钥走环境变量 + `.env`（不提交进仓库），不要硬编码
- 避免在业务代码里裸用 `print`，用 `logging`
- 路径不硬编码绝对路径，统一从配置/环境变量取

## 测试

- 用 `pytest`
- 命令：`pytest -q`
- 新功能至少覆盖核心路径的单元测试；修 bug 时补一个回归测试

## AI/ML 专项

> 以下为 AI/ML 项目的补充约定，非 AI 项目可忽略本节。

### 可复现性

- 固定随机种子（random / numpy / torch 等统一收口到一个 seed 工具函数）
- 数据版本化：数据集变更可追溯（版本号或 DVC 等），训练脚本里记录数据版本
- 超参与配置集中管理（pydantic 配置类或 yaml），不在代码里散落魔法数字

### 数据处理

- 映射表/文本表用 pydantic 或 dataclass 定义，不裸传 dict
- 长耗时数据处理落中间产物（parquet 等），避免每次重跑

### 模型与实验

- 训练入口脚本化（如 `python -m <pkg>.train --config xxx.yaml`），可带参重跑
- 评估指标必须落盘记录（与配置、数据版本、模型产物对应），方便对比实验
- 模型产物命名带版本/时间戳，保存时连同配置快照一起

### 评测与质量

- 改 prompt / 模型 / 检索逻辑时，先建一个小评测集（输入 + 期望行为），改完跑对比，防止"感觉变好了"
- LLM 应用：prompt 模板独立成文件管理，不内联在业务代码字符串里
