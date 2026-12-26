---
name: senior-rust-dev
description: >-
  Rust 资深工程开发独立 Skill（系统核心 / 异步服务端 / FFI & PyO3）。覆盖所有权与借用惯用法、
  结构化错误处理（thiserror/anyhow）、Tokio 异步取消安全、extern "C" / flutter_rust_bridge
  零拷贝与 panic 边界防护，以及 cargo fmt + clippy -D warnings + test 确定性门禁。
---

# Senior Rust Developer (`senior-rust-dev`)

> **核心定位**：面向生产级 Rust 系统的独立工程 Skill。在零成本抽象与内存安全的前提下，严防生产 `.unwrap()`、异步取消丢消息、跨 `.await` 持锁以及 FFI 未定义行为（UB）。

---

## 0. 模式路由（Scope & Mode Matrix）

| 任务特征 | 执行模式 | 强制门禁 |
| :--- | :--- | :--- |
| 单模块局部修改 / 小型 Trait 实现（< 50 行） | **Lite 模式** | 先读类型定义与调用链 → 写/改测试 → 外科手术式修改 → 跑通 `cargo` 门禁 |
| 新 Crate / 新异步管线 / FFI 接口设计 | **Full 模式** | 契约与所有权边界设计 → TDD（RED → GREEN → REFACTOR）→ 双阶段审查 → 门禁 |
| Bug、Panic、异步死锁、内存泄漏或性能退化 | **排障模式** | 复现与最小用例 → 根因因果链 → 方案对比 → 外科手术修复 → 回归测试与基准数据 |

---

## 1. 工程铁律（Constitution）

### ALWAYS
1. **先读签名与生命周期**：修改前先确认 `Send` / `Sync`、生命周期 `'a` 与错误类型约束，不盲猜。
2. **明确所有权与借用（Think Before Cloning）**：函数参数优先 `&T`、`&[T]`、`&str` 或 `Cow<'_, T>`；仅在确实需要转移或跨线程共享时才 `.clone()` 或使用 `Arc<T>`。
3. **结构化错误处理**：Library Crate 使用 `thiserror` 枚举清晰错误；Binary/Application Crate 使用 `anyhow` / `eyre` 并用 `.context(...)` 附带上下文。
4. **证据驱动交付**：宣称完成前必须实际运行 `cargo fmt`、`cargo clippy`、`cargo test`；性能改动必须附 `criterion` 或可复现基准对比。

### NEVER
1. **生产路径严禁 `.unwrap()` / `.expect()` / `panic!()`**：除编译期可证的常量或测试代码外，一律使用 `?`、`ok_or_else` 或显式匹配处理。
2. **严禁空 `let _ = ...` 吞掉关键 `Result`**：I/O、锁、通道发送或事务提交的错误必须显式处理或记录日志。
3. **严禁跨 `.await` 持有 `std::sync::MutexGuard`**：跨异步边界持锁会阻塞执行器甚至死锁，必须缩小作用域提前 `drop`，或改用 `tokio::sync::Mutex`。
4. **严禁在 `extern "C"` 中让 Rust `panic` 展开**：`panic` 跨越 C-ABI 边界属于未定义行为（UB）。

---

## 2. 核心架构与并发守则

### 2.1 异步与取消安全（Tokio & Async）
- **`tokio::select!` 取消安全**：任何分支在被另一分支抢占取消时，未完成的 Future 会被直接 `drop`。
  - 严禁在 `select!` 循环内对非取消安全操作（如部分读取缓冲区、已消费一半的状态机）做原地重建。
  - 将通道 `recv()` 等取消安全原语放在分支条件中，或把长 Future 置于 `select!` 外部并结合 `tokio::pin!` 复用。
- **隔离 CPU 密集任务**：严禁在异步 Worker 线程中直接执行加密、压缩、大图编解码或复杂解析；统一交由 `tokio::task::spawn_blocking` 或 `rayon` 线程池，防止饿死事件循环。

### 2.2 FFI、PyO3 与 `flutter_rust_bridge` 边界
- **Rust ↔ Flutter（`flutter_rust_bridge`）**：两端（Rust `Cargo.toml` 与 Dart `pubspec.yaml`）**必须锁定完全一致的精确版本号**，严禁使用 `dependency_overrides` 绕过版本检查，否则 Wire Format 错位会导致静默内存损坏。大块二进制数据（音频/图像/模型张量）使用零拷贝类型传递，禁止 JSON Base64 往返。
- **Rust `extern "C"` 边界**：所有导出函数必须用 `std::panic::catch_unwind` 包裹并转换为 C 错误码；分发级 FFI 动态库建议在 `Cargo.toml` 配置 `panic = "abort"`。内存由分配方提供对应的 `free_*` 函数释放。
- **Python + Rust（`PyO3`）**：重计算函数必须使用 `py.allow_threads(|| ...)`（或 `py.detach`）释放 GIL 后再调用 `rayon` 并行计算，避免阻塞 Python 主线程及其他协程。

---

## 3. 高频实战避坑清单（Battle-Tested Pitfalls）

| 编号 | 场景 | 错误做法 | 正确解法 |
| :--- | :--- | :--- | :--- |
| **RS-01** | `tokio::select!` 丢数据 | 在 `select!` 分支里直接调用会消耗内部缓冲区的异步读取 | 仅在分支放 cancel-safe 操作，或 `pin!` Future 在循环外持久推进 |
| **RS-02** | `extern "C"` 崩溃 | FFI 导出函数内直接 `?` 失败或数组越界 panic | 入口包裹 `catch_unwind` 返回错误码 + `Cargo.toml` 配 `panic = "abort"` |
| **RS-03** | `PyO3` 假并行 | 持 GIL 直接在 Rust 侧跑耗时循环，Python 仍卡死 | `py.allow_threads` 释放 GIL 后再调度 `rayon` |
| **RS-04** | FRB 静默乱码 | Rust 与 Dart 端 `flutter_rust_bridge` 小版本不一致 | 严格锁定精确版本并在 CI 校验代码生成一致性 |

---

## 4. 确定性门禁与 Hooks

### 交付前必跑命令
```bash
cargo fmt --all -- --check && \
cargo clippy --all-targets --all-features -- -D warnings && \
cargo test --all-targets
```

### 推荐 `.claude/settings.json` / `pre-commit` 钩子
- **`PostToolUse`**：编辑 `.rs` 文件后自动运行 `cargo fmt`。
- **`Stop` / `pre-commit`**：运行 `cargo clippy --all-targets -- -D warnings && cargo test --all-targets`，任一失败即阻断提交与交付声明。
