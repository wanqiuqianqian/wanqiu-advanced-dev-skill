# 成功案例自动进化模板与种子案例库 (`case-evolution-template.md`)

> 本文件供 `senior-software-dev` 在**阶段一（检索复用）**与**第 4 节（成功案例自动进化引擎）**中读写。遵循「暂存区沉淀 (`active`) → 复核升格 (`promoted`) → 溯源回滚 (`deprecated`)」生命周期。

---

## 1. 成功案例标准模板（Success Case Record, SCR）

```yaml
---
id: CASE-YYYYMMDD-NNN
title: 简明标题（一句话概括问题与解法）
bucket: golden-path # golden-path | error-fix | user-correction
stack: [rust | dart | flutter | kotlin | ffi | architecture]
category: [architecture | bugfix | performance | concurrency | testing]
status: active # active | promoted | deprecated
hit_count: 1
provenance: "session/commit/PR 标识（用于溯源与回滚）"
security_sanitized: true # 确认已剥离密钥、内部域名与敏感数据
verified_at: YYYY-MM-DD
rollback_note: "若需回退此规则，应恢复的具体约束或移除的检查项"
---
```

### 问题指纹（Problem Fingerprint）
- **触发症状**：报错信息、异常现象、性能指标或架构冲突点。
- **适用上下文**：语言/框架版本、并发或跨端边界条件。

### 根因分析（Root Cause）
- 为什么会发生？（精确到状态流转、生命周期、所有权或线程模型层面）

### 已验证解法（Verified Solution）
- 核心改动思路（3–5 条要点，附关键代码模式或反模式对比）。

### 适用边界与反例（Guardrails & Non-Goals）
- 什么时候**不应该**套用本方案？

### 确定性验证命令（Verification Gate）
- 证明该方案有效且无回归的具体命令或测试路径。

---

## 2. 种子成功案例库（Seeded Cases）

### `CASE-20261226-001` · Rust `tokio::select!` 异步取消导致状态丢失
- **bucket**: `error-fix` · **stack**: `[rust, concurrency]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：在 `tokio::select!` 循环中读取分片数据或消费通道消息时，高并发下偶发数据丢失或半包状态错乱。
- **根因分析**：`tokio::select!` 当某一分支率先就绪时，会直接 Drop 掉其余分支正在挂起的 `Future`。若被 Drop 的 `Future` 内部持有未提交的局部缓冲（非 Cancellation-Safe），已读取但未消费的数据会静默丢失。
- **已验证解法**：
  1. 将非取消安全的异步读取（如多步 `read_exact`）移出 `select!`，或使用 `tokio_util::sync::CancellationToken` 显式控制退出。
  2. 对必须在 `select!` 中使用的 Future，先通过 `tokio::pin!` 固定在循环外部，仅在分支完成时重置。
  3. 补充模拟高频取消的异步并发单元测试验证零丢包。
- **确定性验证命令**：`cargo test --test async_cancel_safety -- --nocapture`

---

### `CASE-20261226-002` · Flutter 复杂列表掉帧与页面退出后 `StreamSubscription` 泄漏
- **bucket**: `error-fix` · **stack**: `[dart, flutter]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：长列表快速滚动时 Frame Build/Raster 超出 16ms 阈值；页面关闭后仍偶发 `setState() called after dispose()` 异常。
- **根因分析**：`build()` 内存在同步数据转换与匿名闭包重建，且高频局部刷新触发整棵列表树重建；`StatefulWidget` 订阅流后未在 `dispose()` 取消，异步回调晚于组件销毁到达。
- **已验证解法**：
  1. 将数据格式化/排序移出 `build()`，前置到状态层并缓存结果；高频静态子树补全 `const` 构造函数。
  2. 列表项外层按需包裹 `RepaintBoundary`，并用 `ValueKey(item.id)` 稳定节点复用。
  3. 所有 `StreamSubscription` / `AnimationController` 统一在 `dispose()` 中取消释放，异步回调前检查 `if (!mounted) return;`。
- **确定性验证命令**：`flutter analyze --fatal-infos && flutter test test/widget_lifecycle_test.dart`

---

### `CASE-20261226-003` · Kotlin 协程 `runCatching` 吞掉 `CancellationException` 导致任务无法取消
- **bucket**: `error-fix` · **stack**: `[kotlin, concurrency]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：用户退出页面或切换 Tab 后，后台网络请求或轮询协程仍在继续执行，甚至触发后续 UI 状态更新。
- **根因分析**：在挂起函数中使用 `runCatching { ... }` 或 `catch (e: Exception)` 捕获所有异常时，把协程协作取消信号 `CancellationException` 一并吞掉并当作普通业务错误处理，破坏了结构化并发的取消传播链。
- **已验证解法**：
  1. 在 `catch (e: Exception)` 中强制增加 `if (e is CancellationException) throw e`。
  2. 或封装项目级 `suspendRunCatching` 工具函数，显式放行 `CancellationException` 后再返回 `Result<T>`。
  3. 严禁使用 `GlobalScope`，所有异步任务绑定受控 `CoroutineScope`。
- **确定性验证命令**：`./gradlew ktlintCheck detekt test`

---

### `CASE-20261226-004` · KMP / Rust FFI 跨端边界：避免强行包装差异巨大的原生 SDK
- **bucket**: `golden-path` · **stack**: `[architecture, rust, kotlin, flutter, ffi]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：试图在共享层（KMP 或 Rust Core）定义统一 Adapter 强行包装 Android 与 iOS 各自差异巨大的原生网络/权限 SDK，导致平台特有状态不断泄漏进公共接口，维护三份代码且难以测试。
- **根因分析**：底层原生库在生命周期、线程回调与错误模型上语义不一致，强行抽象会产生“最小公分母陷阱”，反而放大跨端序列化与调试成本。
- **已验证解法**：
  1. 将纯业务逻辑、领域状态机与协议解析收拢到纯 Kotlin（KMP `commonMain`）或纯 Rust Core。
  2. 对网络/存储优先选用真正的跨平台原生实现（如 Ktor、Rust `reqwest`/`sqlx`），仅对必须调用系统能力的薄接口做最小 `expect/actual` 或 FFI 回调。
  3. 跨边界数据契约增加版本号与向后兼容字段，兼顾移动端长尾旧版本。
- **确定性验证命令**：`cargo test --workspace && ./gradlew commonTest`

---

### `CASE-20261226-005` · C/C++ `std::string_view` 悬垂引用与跨 FFI 边界内存释放错配
- **bucket**: `error-fix` · **stack**: `[c, cpp, ffi]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：Release 模式下偶发乱码或段错误崩溃（`EXC_BAD_ACCESS` / `SIGSEGV`），但 Debug 下似乎“正常”；或跨动态库/FFI 释放 C++ 返回的缓冲区时堆损坏。
- **根因分析**：函数返回了指向局部临时 `std::string` 的 `std::string_view`（离开作用域即悬垂）；跨 `extern "C"` 边界未由分配方提供 `free_*` 函数，导致不同 CRT/分配器跨边界 `free`。
- **已验证解法**：
  1. 返回值改用拥有所有权的 `std::string` 或调用方传入缓冲区，严禁返回指向局部变量的 `std::string_view` / `std::span`。
  2. 所有 `extern "C"` 边界强制配对 `alloc` / `free_*` 且用 `noexcept` + 错误码兜底，禁止 C++ 异常跨越 C ABI。
  3. 在 CI 中启用 `-fsanitize=address,undefined -fno-omit-frame-pointer` 跑通全量单元测试（`TSan` 单独建 Job 测并发）。
- **确定性验证命令**：`cmake -B build-asan -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" && cmake --build build-asan && ctest --test-dir build-asan --output-on-failure`

---

### `CASE-20261226-006` · Python `asyncio` 事件循环阻塞与未持有引用的 `create_task` 被静默回收
- **bucket**: `error-fix` · **stack**: `[python, asyncio, concurrency]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：FastAPI/异步服务在压测下延迟骤增、心跳超时；同时偶发“触发了后台任务但既没执行完也没任何报错日志”的幽灵现象。
- **根因分析**：协程内直接调用同步阻塞库（如 `requests` 或同步驱动）卡死了单线程事件循环；此外 `asyncio.create_task(...)` 返回的 `Task` 未被变量或集合持有强引用，在执行中途被 Python GC 静默回收。
- **已验证解法**：
  1. 阻塞 I/O 替换为原生异步库（如 `httpx.AsyncClient`），CPU/遗留同步调用统一包裹 `await asyncio.to_thread(...)`。
  2. 并发子任务优先使用 `async with asyncio.TaskGroup()`；确需脱离作用域的后台任务用 `background_tasks = set()` 持有引用并在 `add_done_callback(background_tasks.discard)` 中清理与记录异常。
  3. 启用 `PYTHONASYNCIODEBUG=1` 配合 `pytest-asyncio` 压测验证无慢回调告警。
- **确定性验证命令**：`uv run ruff format --check && uv run ruff check && PYTHONASYNCIODEBUG=1 uv run pytest`

---

### `CASE-20261226-007` · Rust `extern "C"` FFI 跨边界 Panic 导致进程崩溃与 `panic = "abort"` 陷阱
- **bucket**: `error-fix` · **stack**: `[rust, ffi, c]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：Rust 动态库被 C/Flutter/Swift 调用时偶发直接 `SIGABRT` 闪退，且看似已经写了 `std::panic::catch_unwind` 却完全没拦住。
- **根因分析**：`workspace` 根 `Cargo.toml` 的 `[profile.release]` 配置了 `panic = "abort"`，导致所有 `catch_unwind` 静默退化为死代码；同时 Panic 信息中若夹带用户输入或错误 `Debug` 文本，会写入崩溃 Tombstone 造成敏感信息泄露。
- **已验证解法**：
  1. 若 FFI 入口依赖 `catch_unwind` 兜底，workspace 根 `[profile.release]` 必须显式设为 `panic = "unwind"`。
  2. `extern "C"` 入口只做 `catch_unwind` 守卫并委托给纯 Rust 函数，返回结构化状态码（预留专用 `FFI_PANIC` 码），绝不把 Panic 文本或内部错误直接暴露给外部。
  3. 对 `drop` 可能二次 Panic 的负载使用 `ManuallyDrop` 隔离。
- **确定性验证命令**：`cargo test --release --test ffi_panic_boundary`

---

### `CASE-20261226-008` · Python + Rust（`PyO3` + `maturin`）热点路径释放 GIL 并行计算
- **bucket**: `golden-path` · **stack**: `[python, rust, pyo3, performance]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：Python 数据处理流水线 95% 逻辑简单，但单一计算密集型循环（解析/向量计算）耗时数小时并受限于 GIL 无法利用多核。
- **根因分析**：纯 Python 循环与对象装箱开销过高，直接用 C/Cython 又面临复杂的跨平台 Wheel 构建与手动内存安全审计。
- **已验证解法**：
  1. 保持 95% 业务胶水留在 Python，仅将 profiler 确认的单一热点下沉至一个独立 `PyO3` Rust crate（`maturin` 打包）。
  2. 边界传参优先使用零拷贝视图（如 `PyReadonlyArray` / `&[u8]`），避免复杂 Python 对象反复装箱。
  3. 在纯 Rust 计算块外层显式释放 GIL（`py.allow_threads` / `detach`）并配合 `rayon::par_iter()` 实现多核线性扩展（注意释放期间绝不触碰任何 Python 对象）。
- **确定性验证命令**：`uv run maturin develop --release && uv run pytest tests/bench_hotpath.py`

---

### `CASE-20261226-009` · Compose Multiplatform 暴露裸 `List<T>` 引发高频无效重组卡顿
- **bucket**: `error-fix` · **stack**: `[kotlin, compose, performance]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：Kotlin Multiplatform / Jetpack Compose 页面在局部状态更新时，整个列表或无关子组件频繁触发 Recomposition，列表滚动掉帧。
- **根因分析**：`UiState` 数据类直接暴露了标准库 `List<T>`（Compose 编译器默认视标准集合为 Unstable），导致父组件重组时无法跳过子项；或跨模块 DTO 未标记稳定性，破坏了编译器稳定性推断。
- **已验证解法**：
  1. UI 层的 `UiState` 标注 `@Immutable`，集合属性统一使用 `kotlinx.collections.immutable` 的 `PersistentList<T>` / `ImmutableList<T>`（批量修改用 `.mutate { }`）。
  2. 保持 `@Immutable` / `@Stable` 仅存在于 UI 层，严禁将 Compose 运行时注解泄漏到 Domain/Data 层。
  3. 使用 Compose Stability Analyzer 或编译器报告（`composeCompilerReports`）验证核心列表项均为 `skippable`。
- **确定性验证命令**：`./gradlew ktlintCheck detekt test`

---

### `CASE-20261226-010` · C/C++ Release 下 `NDEBUG` 剥离 `assert()` 与 `TSan` 隔离构建检测竞态
- **bucket**: `user-correction` · **stack**: `[c, cpp, concurrency]` · **status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`
- **问题指纹**：Debug 测试全绿，但 Release 编译后出现越界或状态错乱；多线程偶发数据竞争却在 `ASan` 下完全复现不出来。
- **根因分析**：Release 默认定义 `NDEBUG` 会把 `assert(...)` 整行抹除（包括其中的关键前置校验甚至副作用）；`ASan` 只检测内存越界/UAF，无法检测多线程数据竞争（Data Race），且 `TSan` 不能与 `ASan` 混链。
- **已验证解法**：
  1. 关键前置条件与安全不变量严禁只依赖 `assert()`，必须用显式 `if` 判断并返回错误或触发受控中止。
  2. CI 拆分为两个独立 Job：`build-asan`（`-fsanitize=address,undefined`）测内存与未定义行为，`build-tsan`（`-fsanitize=thread`）单独测并发数据竞争。
  3. 在无 Sanitizer 的 Release 构建中也保留 `-Wall -Wextra -Werror` 与 `clang-tidy` 静态门禁。
- **确定性验证命令**：`cmake -B build-tsan -DCMAKE_CXX_FLAGS="-fsanitize=thread -O1 -g" && cmake --build build-tsan && ctest --test-dir build-tsan --output-on-failure`
