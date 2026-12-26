---
name: senior-python-dev
description: >-
  现代 Python 3.11+ 资深工程开发独立 Skill（异步后端 / CLI / 数据管线 / PyO3 扩展）。
  融合 Trail of Bits Modern Python 与社区最佳实践，覆盖 uv + pyproject.toml 工程化、
  ruff + mypy/basedpyright 严格类型、Pydantic v2 边界校验、asyncio.TaskGroup 并发安全、
  SQL 参数化与安全反序列化，以及确定性门禁。
---

# Senior Python Developer (`senior-python-dev`)

> **核心定位**：面向现代 Python 3.11+ 生产项目的独立工程 Skill。彻底告别“脚本式面条代码与隐式 `Any`”，以 `uv` 工具链、严格类型校验、结构化异步并发与安全边界为核心。

---

## 0. 模式路由（Scope & Mode Matrix）

| 任务特征 | 执行模式 | 强制门禁 |
| :--- | :--- | :--- |
| 单模块函数调整 / 独立脚本（< 50 行） | **Lite 模式** | 检查类型注解与异常链 → 补写 `pytest` 用例 → 外科手术修改 → 跑通 `ruff + pytest` |
| 新服务模块、异步管线、数据模型重构 | **Full 模式** | Pydantic/类型契约设计 → TDD（`pytest` + `pytest-asyncio`）→ 双阶段审查 → 门禁 |
| 异步事件循环卡死、后台任务静默丢失、类型错误 | **排障模式** | 复现与堆栈/事件循环诊断 → 根因因果链 → 方案对比 → 修复 → 回归测试 |

---

## 1. 工程铁律（Constitution）

### ALWAYS
1. **现代工具链一体化（`uv` + `pyproject.toml`）**：统一使用 `uv` 管理虚拟环境与依赖（`uv add` / `uv run`），提交 `uv.lock` 锁定可复现环境；开发/测试依赖放入 `[dependency-groups]`；推荐 `src/<pkg>/` 布局，独立脚本使用 PEP 723 内联元数据。
2. **全量严格类型注解**：所有公共函数与类方法必须标注完整参数与返回类型，启用 `mypy --strict` / `basedpyright` / `ty`；优先使用 `pathlib.Path` 替代裸字符串路径。
3. **数据边界显式校验**：外部 API 请求、环境变量与配置文件统一使用 **Pydantic v2**（`BaseModel`）校验；内部纯值对象使用 `@dataclass(frozen=True, slots=True)`。
4. **保留异常因果链**：捕获异常并转换为领域异常时，必须使用 `raise DomainError(...) from err` 保留原始堆栈上下文。

### NEVER
1. **严禁在 `async def` 中调用同步阻塞 I/O**：禁止在异步协程内直接调用 `requests.get`、`time.sleep`、同步数据库驱动或重 CPU 循环，必须改用 `httpx.AsyncClient` / `asyncio.sleep` / `asyncio.to_thread(...)`。
2. **严禁丢弃 `asyncio.create_task` 返回的 Task 引用**：仅写 `asyncio.create_task(job())` 不保存引用时，Python GC 可能在任务完成前将其静默回收！必须存入集合（配合 `add_done_callback(tasks.discard)`）或改用 `asyncio.TaskGroup`。
3. **严禁使用可变默认参数**：禁止 `def f(items: list[str] = []):`，一律使用 `None` 哨兵或 `field(default_factory=list)`。
4. **严禁不安全反序列化与 SQL 拼接**：禁用 `pickle.loads` 与 `yaml.load`（必须 `yaml.safe_load`）；严禁 f-string 拼接 SQL，必须使用参数化查询。

---

## 2. 异步并发与跨语言（PyO3）守则

### 2.1 结构化并发（`asyncio.TaskGroup`）
- Python 3.11+ 并发子任务优先使用 `async with asyncio.TaskGroup() as tg:`，确保任一子任务失败时自动取消同组其他任务并聚合异常（`ExceptionGroup`），杜绝“孤儿任务”泄漏。
- 必须捕获并处理 `asyncio.CancelledError` 时，清理资源后**必须重新 `raise`**，不可吞掉取消信号。

### 2.2 Python + Rust（`PyO3`）混合加速
- 当计算密集型逻辑下沉到 Rust `PyO3` 扩展时，若期望多线程/异步真正并发提速，Rust 侧必须先调用 `py.allow_threads(|| ...)` 释放 GIL，再交由 `rayon` 并行执行。

---

## 3. 高频实战避坑清单（Battle-Tested Pitfalls）

| 编号 | 场景 | 错误做法 | 正确解法 |
| :--- | :--- | :--- | :--- |
| **PY-01** | 异步服务假死 | `async def` 里调用 `requests` 或 `time.sleep(1)` 阻塞整个事件循环 | 改用 `httpx.AsyncClient` / `asyncio.sleep` 或 `asyncio.to_thread` |
| **PY-02** | 后台任务神秘消失 | 裸调 `asyncio.create_task(...)` 未保存引用被 GC 回收 | 使用 `TaskGroup`，或 `background_tasks.add(task)` + `done_callback` |
| **PY-03** | 跨请求串数据 | `def add_item(x, buf=[]):` 共享可变默认列表 | 改为 `buf: list[str] \| None = None`，内部初始化新列表 |
| **PY-04** | 安全漏洞 | `yaml.load(data)` 或 `f"SELECT * FROM u WHERE id={uid}"` | `yaml.safe_load(data)` + 驱动参数化查询 |

---

## 4. 确定性门禁与 Hooks

### 交付前必跑命令
```bash
uv run ruff format --check && \
uv run ruff check && \
uv run mypy --strict src && \
uv run pytest
```

### 推荐 `.claude/settings.json` / `pre-commit` 钩子
- **`PostToolUse`**：编辑 `.py` 文件后自动运行 `uv run ruff format && uv run ruff check --fix`。
- **`Stop` / `pre-commit`**：执行 `ruff format --check && ruff check && pytest`，存在格式、Lint 或测试失败即阻断交付。
