# 更新日志（Changelog）

本项目版本号遵循三段式：小更新递增第三段（如 `1.0.1`），大更新递增第二段（如 `1.1.0`）。

## [1.3.0] - 2026-12-27

### 变更
- 仓库目录按根目录平铺重组：主技能移入 `senior-software-dev/`
  （`SKILL.md` + `references/` + `scripts/`），五种独立语言 Skill 移到根目录
  `senior-rust-dev/`、`senior-flutter-dev/`、`senior-kotlin-dev/`、
  `senior-cpp-dev/`、`senior-python-dev/`，单文件合集版移到根目录
  `senior-software-dev-all-in-one.md`；旧路径 `skills/`、`docs/`、根目录
  `SKILL.md`/`references/`/`scripts/` 已删除。
- README 结构树与软链接装法、主技能 3.6 路由链接、CONTRIBUTING 路径同步新结构。
  协议仍为 CC BY-NC-SA 4.0 禁止商用，未动。

## [1.2.1] - 2026-12-27

### 变更
- README 技术栈徽章与简介补齐 C/C++、Python 五语言口径；
  安装说明新增单语言 Skill 软链接装法。协议仍为 CC BY-NC-SA 4.0 禁止商用，未动。

## [1.2.0] - 2026-12-27

### 新增
- 独立语言开发 Skill 五件套 `skills/`：`senior-python-dev`（Python 3.11+ / uv）、
  `senior-cpp-dev`（现代 C/C++ / Sanitizers）、`senior-kotlin-dev`（Kotlin / KMP）、
  `senior-flutter-dev`（Dart / Flutter）、`senior-rust-dev`（Rust / FFI & PyO3），
  每件可独立安装，单语言任务不依赖总规范。
- `SKILL.md` 新增 3.6 独立语言 Skill 路由表；README 特性、结构树与安装说明同步。

## [1.1.0] - 2026-12-27

### 新增
- `SKILL.md` 与单文件版新增 C/C++（RAII、ABI 边界、ASan/UBSan/TSan 门禁）
  与 Python（uv/ruff、严格类型、asyncio 结构化并发）工程守则。
- 案例库新增 `CASE-20261226-005` ~ `010`（C/C++ 悬垂引用、Python asyncio、
  Rust FFI panic、PyO3 GIL、Compose 重组、NDEBUG/TSan）。
- hooks 新增 Python（ruff）与 C/C++（clang-format、CMake+ASan ctest）格式化与门禁。

### 变更
- 仓库所有者用户名由 QSQ772 改为 wanqiuqianqian，README 克隆地址、
  LICENSE 与 CONTRIBUTING 版权署名同步更新。

## [1.0.1] - 2026-12-27

### 变更
- **开源协议由 MIT 改为 CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享），禁止商用**；
  此前按 MIT 取得的副本仍适用原条款，新分发一律按新协议。
- README 徽章、结构树与协议章节同步更新。

### 新增
- 架构图 `assets/architecture.svg`（内嵌原图），README 新增「架构总览」章节展示。
- `CONTRIBUTING.md` 贡献指南（含非商用许可约定）。
- `.gitignore` 与本更新日志。

## [1.0.0] - 2026-12-26

### 新增
- 初始发布：`SKILL.md` 主规范（模式路由与工程铁律）。
- `references/` 四件：十二阶段排障协议、多端实战手册、Hooks 与自动化、案例进化模板。
- `scripts/evolve_case.py` 零依赖案例进化 CLI（search / hit / promote-check / add / deprecate）。
- `docs/senior-software-dev-all-in-one.md` 单文件完整版。
