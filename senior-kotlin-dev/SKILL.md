---
name: senior-kotlin-dev
description: >-
  Kotlin 与 KMP（Kotlin Multiplatform）资深工程开发独立 Skill（Android / Compose / KMP / 服务端）。
  覆盖结构化并发（CoroutineScope / CancellationException 透传）、不可变状态与 sealed interface、
  Compose 重组稳定性（PersistentList）、KMP Interface+DI 与 SKIE Swift 互操作，以及 ktlint/detekt 门禁。
---

# Senior Kotlin & KMP Developer (`senior-kotlin-dev`)

> **核心定位**：面向 Android、Compose Multiplatform、KMP 共享模块与 Kotlin 服务端的独立工程 Skill。守住结构化并发、空安全、Compose 重组性能与 iOS/桌面跨端体验底线。

---

## 0. 模式路由（Scope & Mode Matrix）

| 任务特征 | 执行模式 | 强制门禁 |
| :--- | :--- | :--- |
| 单文件逻辑调整 / 小型 Composable（< 50 行） | **Lite 模式** | 检查协程作用域与空安全 → 写/改单元测试 → 外科手术式修改 → 跑通 Gradle 门禁 |
| KMP 共享模块、状态机重构、多端 UI 适配 | **Full 模式** | 契约与 `Interface + DI` 设计 → TDD → 双阶段审查 → 门禁 |
| 协程泄漏、异常被吞、Compose 卡顿或 iOS 桥接异常 | **排障模式** | 复现与堆栈证据 → 根因因果链 → 方案对比 → 外科手术修复 → 回归测试 |

---

## 1. 工程铁律（Constitution）

### ALWAYS
1. **结构化并发**：所有协程必须绑定受控的 `CoroutineScope`（如 `viewModelScope`、生命周期绑定 Scope 或显式注入的 SupervisorScope），且**显式注入 `CoroutineDispatcher`**（禁止硬编码 `Dispatchers.IO` 导致无法单测）。
2. **`CancellationException` 必须重新抛出**：使用 `try/catch` 或 `runCatching` 捕获 `Throwable` / `Exception` 时，遇到 `CancellationException` 必须立即 `throw e`，绝不能吞掉取消信号。
3. **只读优先与穷尽分支**：优先使用 `val` 与只读集合（`List` / `Map`）；状态建模使用 `sealed interface` / `sealed class` 配合无 `else` 的穷尽 `when`，让编译器兜底新增状态。
4. **KMP 优先「纯接口 + DI」**：在 `commonMain` 定义清晰接口并通过依赖注入提供各平台实现，尽量减少笨重的 `expect/actual` 声明。

### NEVER
1. **严禁使用 `GlobalScope`**：会导致生命周期失控、内存泄漏与测试不可控。
2. **严禁使用 `!!`（非空断言）**：空值风险必须通过 `?.`、`?:`、契约校验或不可空域模型在编译期消除。
3. **严禁 `runCatching` 无条件吞掉所有异常**：`runCatching` 默认捕获 `Throwable`（含 `CancellationException`），在协程内直接裸用会破坏结构化并发取消传播。
4. **严禁在 `commonMain` 引入平台强耦合假设**：如直接假设存在传统文件系统路径或无沙盒限制。

---

## 2. Compose 性能与 KMP 多端实战守则

### 2.1 Compose / Compose Multiplatform 重组稳定性
- **消除不稳定集合参数**：标准 Kotlin `List<T>`、`Map<K, V>` 在 Compose 编译器中默认被视为 Unstable，每次父组件重组都会连带触发子 Composable 无效重组。
  - 状态类（`@Immutable` / `@Stable`）中的列表字段统一使用 `kotlinx.collections.immutable.PersistentList<T>`（`ImmutableList`）。
- **状态提升与派生状态**：频繁变化的滚动偏移或过滤条件使用 `derivedStateOf` 收敛重组范围；避免在 Composable 函数体直接做集合排序或正则编译（用 `remember(key)` 缓存）。

### 2.2 KMP + iOS / Desktop 跨端避坑
- **iOS Swift 互操作（SKIE）**：KMP 模块向 Swift 暴露 `Flow`、`sealed interface` 与 `suspend` 函数时，配合 **Touchlab SKIE** 插件生成原生 Swift `AsyncSequence` 与完整 `enum`，消除 Objective-C 桥接胶水与空类型丢失。
- **平台存储与权限边界**：
  - **Windows**：数据写入 `%LOCALAPPDATA%` / `%APPDATA%`，禁止写入安装目录（无管理员权限会失败）。
  - **macOS**：遵循 App Sandbox，仅访问安全作用域目录或应用容器。
  - **iOS**：敏感凭据存 Keychain 且注意锁屏可访问性（`kSecAttrAccessibleAfterFirstUnlock`），防止后台唤醒读取失败。

---

## 3. 高频实战避坑清单（Battle-Tested Pitfalls）

| 编号 | 场景 | 错误做法 | 正确解法 |
| :--- | :--- | :--- | :--- |
| **KT-01** | 协程取消失效 | `runCatching { ... }` 直接包裹 `suspend` 块导致 `CancellationException` 被当成业务失败 | 封装 `suspendRunCatching`，捕获 `CancellationException` 后立即 `throw` |
| **KT-02** | Compose 列表掉帧 | `UiState(val items: List<Item>)` 每次更新无关字段都全量重组列表 | 改用 `PersistentList<Item>` + `@Immutable` + `LazyColumn(key = ...)` |
| **KT-03** | KMP 维护困难 | 到处写零散的 `expect fun` 导致平台适配碎片化 | 统一抽象 `commonMain` 接口，各端实现通过 Koin/Metro 注入 |
| **KT-04** | 单测无法控制时间 | 函数内部写死 `Dispatchers.IO` 与 `delay()` | 构造函数注入 `CoroutineDispatcher`，测试使用 `StandardTestDispatcher` |

---

## 4. 确定性门禁与 Hooks

### 交付前必跑命令
```bash
./gradlew ktlintCheck detekt test
```
*(KMP 项目按需执行 `./gradlew ktlintCheck detekt jvmTest` 或对应目标平台测试任务。)*

### 推荐 `.claude/settings.json` / `pre-commit` 钩子
- **`PostToolUse`**：编辑 `.kt` / `.kts` 文件后自动运行 `./gradlew ktlintFormat`（或 `ktlint -F`）。
- **`Stop` / `pre-commit`**：运行 `./gradlew ktlintCheck detekt test`，存在 Lint 违规或测试失败即阻断交付。
