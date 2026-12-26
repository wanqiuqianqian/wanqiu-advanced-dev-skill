---
name: senior-flutter-dev
description: >-
  Dart 与 Flutter 资深工程开发独立 Skill（Mobile / Desktop / Web 全端客户端）。覆盖 Sound Null Safety、
  不可变状态建模、约束驱动自适应布局（LayoutBuilder / NavigationRail）、长列表与重绘性能优化、
  StreamSubscription/Controller 生命周期释放，以及 flutter_rust_bridge 跨端联调与门禁。
---

# Senior Flutter & Dart Developer (`senior-flutter-dev`)

> **核心定位**：面向 Mobile / Desktop / Web 全端 Flutter 应用的独立工程 Skill。兼顾 60/120fps 渲染流畅度、生命周期零泄漏与响应式多端适配。

---

## 0. 模式路由（Scope & Mode Matrix）

| 任务特征 | 执行模式 | 强制门禁 |
| :--- | :--- | :--- |
| 单页面样式微调 / 小型 Widget 封装（< 50 行） | **Lite 模式** | 检查状态流与约束 → 写 Widget 测试 → 外科手术式修改 → 跑通 `dart/flutter` 门禁 |
| 新模块、状态管理重构、响应式壳层、FFI 联调 | **Full 模式** | 状态契约与布局断点设计 → TDD（Unit + Widget Test）→ 审查 → 门禁 |
| 卡顿掉帧、布局溢出、内存泄漏或平台兼容异常 | **排障模式** | 复现与 DevTools 帧耗时采样 → 根因因果链 → 方案对比 → 修复 → 真实设备验证标注 |

---

## 1. 工程铁律（Constitution）

### ALWAYS
1. **不可变状态与 Sound Null Safety**：数据模型使用 `final` 字段 + `copyWith`（或 `freezed`），严禁在 `State` 外直接可变修改共享状态。
2. **尽可能 `const`**：所有无动态参数的 Widget 与边缘修饰（`SizedBox`、`EdgeInsets`、`Icon`、`TextStyle`）优先声明 `const`，降低 Widget 树重建开销。
3. **约束驱动布局（Constraints go down, sizes go up）**：使用 `LayoutBuilder`、`Expanded`、`Flexible`、`ConstrainedBox` 响应父级约束，适应不同屏幕与系统字体缩放（`textScaler`）。
4. **成对申请与释放资源**：在 `initState()` 创建的 `AnimationController`、`TextEditingController`、`FocusNode`、`ScrollController` 与 `StreamSubscription`，**必须在 `dispose()` 中全部释放/取消**。

### NEVER
1. **严禁在 `build()` 中执行副作用或异步请求**：禁止在 `build()` 内发起网络请求、数据库写入、初始化 Controller 或做 O(N) 重计算。
2. **严禁对长列表使用 `Column` + `SingleChildScrollView`**：海量条目必须使用 `ListView.builder` / `SliverList` 按需懒加载，避免首帧全量构建 OOM 或卡顿。
3. **严禁写死屏幕宽高或忽略安全区**：禁止硬编码像素尺寸充当响应式适配；涉及刘海屏/手势条必须使用 `SafeArea`。
4. **严禁忽略 `mounted` 检查**：在 `async` 回调之后访问 `context` 或调用 `setState` 前，必须检查 `if (!mounted) return;`（或 `context.mounted`）。

---

## 2. 多端适配与高性能渲染守则

### 2.1 全端自适应壳层（Mobile / Tablet / Desktop / Web）
- **断点导航切换**：窄屏（`< 600dp`）使用 `BottomNavigationBar` / `NavigationBar`；宽屏（`>= 600dp` / `>= 840dp`）切换为 `NavigationRail` 或可展开侧边栏 + Master-Detail 双栏布局。
- **输入方式兼顾**：桌面端与 Web 端必须支持鼠标悬停态（`MouseRegion` / `InkWell`）、焦点高亮（`FocusableActionDetector`）与键盘快捷键，不假设只有触控操作。

### 2.2 渲染性能与跨端 FFI
- **局部重绘隔离**：高频动画（如波形图、进度条、倒计时）使用 `RepaintBoundary` 隔离，避免触发整个父级页面重绘。
- **精准列表 Diff**：动态增删/重排列表项必须提供稳定业务 `ValueKey` / `ObjectKey`，禁止使用列表索引作为 Key 导致状态错位。
- **计算下沉**：JSON 大包解析或图像处理使用 `Isolate.run(...)` 移出 UI 主 Isolate。
- **与 Rust 联调（`flutter_rust_bridge`）**：`pubspec.yaml` 中的 `flutter_rust_bridge` 版本必须与 Rust `Cargo.toml` 完全一致，严禁 `dependency_overrides` 覆盖。

---

## 3. 高频实战避坑清单（Battle-Tested Pitfalls）

| 编号 | 场景 | 错误做法 | 正确解法 |
| :--- | :--- | :--- | :--- |
| **FL-01** | 列表滑动掉帧 | `SingleChildScrollView` + `Column` + `.map()` 一次性渲染数百项 | 改用 `ListView.builder` / `SliverList` + `const` 子项 + `RepaintBoundary` |
| **FL-02** | 页面退出后报错 | `StreamSubscription` 未在 `dispose()` 取消，后台触发 `setState` | `dispose()` 中统一 `cancel()` / `dispose()` + 异步回调检查 `mounted` |
| **FL-03** | 小屏文字溢出 | 固定高度 `Container` + 未包裹 `Flexible` 的 `Text` | 使用 `Expanded`/`Flexible` + `maxLines`/`overflow` + `LayoutBuilder` |
| **FL-04** | 大字号适配崩溃 | 假设系统字体永远 1.0x，固定行高截断文本 | 允许垂直弹性扩展，测试 1.5x~2.0x 字体缩放下的可达性 |

---

## 4. 确定性门禁与 Hooks

### 交付前必跑命令
```bash
dart format --output=none --set-exit-if-changed . && \
flutter analyze --fatal-infos && \
flutter test
```

### 推荐 `.claude/settings.json` / `pre-commit` 钩子
- **`PostToolUse`**：编辑 `.dart` 文件后自动运行 `dart format`。
- **`Stop` / `pre-commit`**：执行 `dart format --output=none --set-exit-if-changed . && flutter analyze --fatal-infos && flutter test`，存在任何 info/warning 或测试失败即阻断交付。
