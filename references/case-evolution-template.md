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
