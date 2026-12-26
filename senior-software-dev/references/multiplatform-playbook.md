# 多端开发实战手册 (`multiplatform-playbook.md`)

> 提炼自 Git 社区与生产案例（`flutter_rust_bridge`、Flutter Adaptive UI、Touchlab SKIE、KMP/Compose Multiplatform 生产复盘），专用于指导 **Rust + Flutter + Kotlin/KMP** 跨端架构、桥接与平台适配。

---

## 1. Rust ↔ Flutter 跨端核心（`flutter_rust_bridge` 实战守则）

### 1.1 严禁依赖版本漂移（防止静默内存损坏）
- 生成的 Dart FFI 胶水代码与 Rust 侧 runtime crate 共享内部 Wire Format，**次版本不匹配往往不会编译报错，而是直接导致静默内存布局错乱**。
- **守则**：`pubspec.yaml` 与 `Cargo.toml` 中的 `flutter_rust_bridge` 必须严格锁定精确版本，**严禁用 `dependency_overrides` 强行绕过版本冲突**；每次升级必须同步重新运行 `codegen` 并跑通全端集成测试。

### 1.2 零拷贝与线程模型分工
- **UI 零阻塞**：Dart 主 Isolate 只负责 UI 与轻量状态；异步 I/O 走 Rust `async fn`，CPU 密集型计算（加密、音视频、向量检索）交由 Rust 线程池，避免阻塞 Dart 事件循环。
- **大数据传输**：大块二进制（如图像帧、Embedding 向量、`Vec<u8>`）使用 `Uint8List` 零拷贝传递，避免 JSON/Protobuf 反复序列化开销。
- **CI/CD 工具链固化**：提前在 CI 固化 Android NDK、iOS `cargo-lipo`/XCFramework、Desktop 动态库与 Web Wasm 的交叉编译脚本与产物校验。

---

## 2. Flutter 全端适配（Mobile / Tablet / Desktop / Web）

### 2.1 基于“约束”而非“屏幕尺寸”布局
- **优先 `LayoutBuilder`**：用 `LayoutBuilder` 获取父容器真实可用约束，配合 `Expanded` / `Flexible` / `AspectRatio` 弹性分配空间；**禁止写死固定宽高**（如 `Container(width: 300, height: 200)`）。
- **克制使用 `MediaQuery`**：`MediaQuery` 仅用于顶层断点判断或安全区/边距微调，不应驱动局部组件布局。

### 2.2 自适应导航壳与输入兼容
- **导航壳切换**：移动端使用 `BottomNavigationBar`，平板/桌面/Web 自动切换为 `NavigationRail` 或侧边栏 + **Master-Detail 分栏**。
- **多模态输入**：桌面与 Web 端必须同时兼容鼠标悬停（`MouseRegion`）、右键菜单、键盘快捷键（`Shortcuts` / `Actions`）与焦点遍历。
- **文本防溢出**：所有动态文本配合 `Flexible` / `Expanded` 与 `overflow: TextOverflow.ellipsis`，并在测试中覆盖系统无障碍大字号场景。

---

## 3. Kotlin Multiplatform（KMP）与 iOS / 桌面端实战

### 3.1 iOS / Swift 互操作（Objective-C 桥接陷阱）
- Kotlin 编译至 iOS 默认生成 Objective-C 头文件，`suspend fun`、`Flow` 与 `sealed class` 在 Swift 中直接调用体验差且易丢类型信息。
- **守则**：生产级 KMP + SwiftUI 项目必须引入 **SKIE**（或 `KMP-NativeCoroutines`），将 `Flow` 转换为原生 Swift `AsyncSequence` 并补全 `sealed` 穷尽式枚举；向 Swift 暴露的 Kotlin 状态对象应保持不可变。

### 3.2 `Interface + DI` 优于 `expect/actual`
- 当共享层需要调用平台原生 SDK（如 iOS Keychain、生物识别、登录/支付 SDK）时，**优先在 `commonMain` 定义纯接口，并通过依赖注入（如 Koin）由各端注入实现**（包括直接注入 Swift 实现），而非堆砌 `expect/actual`。这样共享层保持纯 Kotlin、可单测且不泄漏平台语义。

### 3.3 多端存储、沙盒与权限踩坑清单
- **Windows 数据目录**：切勿将 SQLite/本地状态写入随应用更新被覆盖的安装目录，必须使用系统标准 AppData 路径，防止版本升级时**静默丢数据**。
- **macOS 沙盒**：启用 App Sandbox 后，文件读写与网络访问必须在 Entitlements 中显式声明权限。
- **iOS Keychain 后台访问**：后台任务读取 Keychain 时必须显式设置正确的 `kSecAttrAccessible` 属性，避免设备锁屏后读取失败。
- **移动端长尾发布成本**：应用商店审核周期与旧版本用户长尾（可达数年）决定了移动端架构与本地 Schema 必须**向后兼容 + 渐进迁移**。
