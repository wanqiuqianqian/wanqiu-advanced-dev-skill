---
name: senior-cpp-dev
description: >-
  C 与 C++ 资深工程开发独立 Skill（现代 C11/C17 与 C++17/20/23 / 原生核心 / JNI & FFI）。
  融合 CppCoreGuidelines 与 Google Sanitizers 最佳实践，覆盖 RAII 智能指针、std::span/string_view
  悬垂引用防护、NDEBUG assert 陷阱、extern "C" 异常隔离与 ASan/UBSan/TSan 确定性门禁。
---

# Senior C / C++ Developer (`senior-cpp-dev`)

> **核心定位**：面向高性能原生核心、嵌入式/系统组件与跨语言 FFI 库（JNI / Python / Rust / Flutter）的独立工程 Skill。以零内存泄漏、零未定义行为（UB）与可验证的 Sanitizer 门禁为核心。

---

## 0. 模式路由（Scope & Mode Matrix）

| 任务特征 | 执行模式 | 强制门禁 |
| :--- | :--- | :--- |
| 单文件局部函数修复 / 小型工具类（< 50 行） | **Lite 模式** | 检查指针所有权与边界 → 补写单元测试 → 外科手术修改 → 跑通 `ASan + UBSan` |
| 新原生模块、内存池、跨语言 C-ABI 接口 | **Full 模式** | 所有权与 ABI 契约设计 → TDD（GTest/Catch2）→ 双阶段审查 → 多 Sanitizer 门禁 |
| 段错误（Segfault）、UAF、数据竞争或随机崩溃 | **排障模式** | 复现（开启 ASan/UBSan/TSan）→ 根因因果链 → 方案对比 → 修复 → 回归测试 |

---

## 1. 工程铁律（Constitution）

### ALWAYS
1. **RAII 与明确所有权（C++ Core Guidelines）**：独占资源用 `std::unique_ptr`，共享资源用 `std::shared_ptr`；非拥有只读视图用 `std::span<const T>` / `std::string_view`；自定义类型遵循 **Rule of Zero**。
2. **默认 `const` / `constexpr` 与现代错误表达**：优先编译期常量与只读引用；用 `std::optional`、`std::variant` 或 `std::expected`（C++23）替代魔法错误码（`-1` / `nullptr`）。
3. **现代 C 安全守则**：所有缓冲区传参必须成对传递 `(ptr, len)`；使用 `snprintf` / `memcpy_s` 等有界函数；显式检查整数溢出与函数返回值；多资源函数采用单一 `goto cleanup` 退出路径。
4. **Sanitizers 常态化测试**：测试构建默认开启 `-fsanitize=address,undefined -fno-omit-frame-pointer`（`ASan + UBSan`），多线程模块额外建立独立的 `TSan` 构建。

### NEVER
1. **现代 C++ 严禁裸 `new` / `delete`**：禁止手动管理裸堆指针生命周期，防止异常路径或早退漏释放。
2. **严禁 C++ 异常跨越 `extern "C"` / JNI / FFI 边界**：所有跨语言边界函数必须 `noexcept` 并内部 `catch (...)` 转为错误码。
3. **严禁仅用 `assert()` 守护运行时关键不变量**：Release 构建下 `-DNDEBUG` 会彻底剥离 `assert()` 及其内部表达式（包括副作用），关键校验必须使用显式 `if (...) return err;`。
4. **严禁混链 `ASan` 与 `TSan`，严禁将 Sanitizer 构建产物发布到生产/高权限环境**。

---

## 2. 内存安全、ABI 边界与并发细节

### 2.1 `std::string_view` 与 `std::span` 悬垂引用防护
- `std::string_view` / `std::span` **不拥有内存**。
- **高危反模式**：函数返回 `std::string_view` 指向局部 `std::string`，或用 `std::string_view sv = make_temp_string();` 接收函数返回的临时 `std::string`（临时对象在分号处立即析构，`sv` 变为悬垂指针）。
- **铁律**：返回拥有数据的函数必须返回 `std::string` / `std::vector`；仅在参数传递（调用期间生命周期有保证）或指向静态字面量时使用 `string_view` / `span`。

### 2.2 跨语言 `extern "C"` 内存分配与释放对称
- C/C++ 库分配并返回给 Python / Dart / Rust / Java 的堆内存，**必须由同一分配器提供配套 `free_*` 释放函数**（如 `my_lib_free_buffer(uint8_t* ptr)`），严禁让调用方直接调另一侧 CRT 的 `free()`（Windows 多 CRT 堆隔离下会直接崩溃）。

---

## 3. 高频实战避坑清单（Battle-Tested Pitfalls）

| 编号 | 场景 | 错误做法 | 正确解法 |
| :--- | :--- | :--- | :--- |
| **CPP-01** | `string_view` UAF | `std::string_view sv = build_str();` 接临时对象 | 需要持久持有时用 `std::string`；`string_view` 仅作只读入参 |
| **CPP-02** | Release 行为突变 | `assert(init_device());` 把带副作用或关键校验放进 `assert` | 改用显式 `if (!init_device()) return ErrCode;` 保证 Release 生效 |
| **CPP-03** | 跨语言释放崩溃 | C++ `new[]` 分配内存，外部语言 FFI 用 `libc::free` 释放 | 暴露对称 `extern "C" void mylib_free(...)` 由分配方释放 |
| **CPP-04** | 多线程偶发损坏 | 仅跑普通单测未开线程检测，且把 ASan 与 TSan 混在一个 Target | 独立配置 `build-tsan`（`-fsanitize=thread`）专项跑并发测试 |

---

## 4. 确定性门禁与 Hooks

### 交付前必跑命令
```bash
clang-format --dry-run --Werror $(git ls-files '*.c' '*.cpp' '*.h' '*.hpp') && \
cmake -B build-asan -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer" && \
cmake --build build-asan && \
ctest --test-dir build-asan --output-on-failure
```

### 推荐 `.claude/settings.json` / `pre-commit` 钩子
- **`PostToolUse`**：编辑 `.c` / `.cpp` / `.h` / `.hpp` 后自动运行 `clang-format -i`。
- **`Stop` / `pre-commit`**：执行格式校验 + `build-asan` 编译与 `ctest`，失败则阻断交付。
