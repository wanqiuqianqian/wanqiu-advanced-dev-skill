# wanqiu-advanced-dev-skill

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](LICENSE)
[![Agent Skills Standard](https://img.shields.io/badge/Agent%20Skills-Open%20Standard-indigo.svg)](#)
[![Tech Stack](https://img.shields.io/badge/Stack-C%20%2F%20C%2B%2B%20%7C%20Python%20%7C%20Rust%20%7C%20Dart%20%2F%20Flutter%20%7C%20Kotlin%20%2F%20KMP-emerald.svg)](#)

> **让 AI 编程助手像资深软件工程师一样思考、排障与持续进化。**  
> 融合 `obra/superpowers`、`anthropics/skills`、`self-improving-agent`、`andrej-karpathy-skills` 与 `CppCoreGuidelines` 等 Git 开源社区工程实践，专为 **C / C++、Python、Rust、Dart/Flutter、Kotlin (Android / KMP)** 全栈与多端开发打造。

---

## 架构总览

![架构总览](assets/architecture.svg)

`SKILL.md` 作为路由与总规范（Router & Constitution），向下分发到多端实战手册、
十二阶段排障协议与 Hooks 自动化三条支线；所有实战经验经案例进化模板三类捕获、
人工复核升格后回流主规范，形成自动进化闭环（`hit_count >= 2` 触发升格检查）。

---

## 核心特性

1. **模式路由矩阵（Mode Router）**：自动识别 **Lite（局部修改）**、**Full（跨模块/架构开发）** 与 **独立排障协议（Bug/性能/UI 异常）**，避免小改动过度设计或大改动裸奔。
2. **十二阶段独立排障与验证协议**：严格执行「问题接收 → 复现与证据 → 12 维度根因因果链 → 影响面 → 方案对比 → 外科手术式修复 → 6 层测试 → 真机诚实标注 → 最终验收 → 八段式修复报告 → 关联图 → P0–P4 优先级」。
3. **成功案例自动进化引擎（Auto-Evolution Engine）**：采用「三类捕获（`golden-path` / `error-fix` / `user-correction`）→ 脱敏暂存 → 命中统计 → 人工复核升格 → 溯源回滚」闭环，配套零依赖 CLI 脚本 `senior-software-dev/scripts/evolve_case.py`。
4. **Rust / Flutter / Kotlin 多端实战守则**：涵盖 `flutter_rust_bridge` 精确锁版本与零拷贝、Flutter 约束驱动自适应布局、KMP + SKIE Swift 桥接及桌面/iOS 存储沙盒避坑。
5. **Hooks 确定性硬门禁**：将敏感文件拦截、编辑后自动格式化与交付前测试门禁交给 `.claude/settings.json` 与 Git `pre-commit`，不依赖模型记忆。
6. **独立语言开发 Skill（根目录平铺）**：Python、C/C++、Kotlin、Flutter、Rust 五种语言各一份可独立安装的资深开发 Skill（`senior-python-dev` / `senior-cpp-dev` / `senior-kotlin-dev` / `senior-flutter-dev` / `senior-rust-dev`），单语言任务直接加载对应子 Skill，不依赖总规范。

---

## 仓库结构

```text
wanqiu-advanced-dev-skill/
├── README.md                                 # 仓库介绍与使用指南
├── LICENSE                                   # CC BY-NC-SA 4.0（禁止商用）
├── CONTRIBUTING.md                           # 贡献指南
├── CHANGELOG.md                              # 更新日志
├── assets/
│   └── architecture.svg                      # 架构总览图
├── senior-software-dev/                      # 旗舰全栈多端主技能（含 12 阶段排障 + 进化引擎）
│   ├── SKILL.md                              # 主入口与总规范（Router & Constitution）
│   ├── references/
│   │   ├── case-evolution-template.md        # SCR 成功案例模板与种子案例库
│   │   ├── multiplatform-playbook.md         # Rust / Flutter / KMP 多端实战手册
│   │   ├── hooks-and-automation.md           # Claude Code Hooks 与 Git 钩子指南
│   │   └── issue-resolution-protocol.md      # 十二阶段独立排障与验证协议
│   └── scripts/
│       └── evolve_case.py                    # 零依赖案例检索、命中统计与升格检查脚本
├── senior-rust-dev/SKILL.md                  # Rust 独立技能
├── senior-flutter-dev/SKILL.md               # Dart / Flutter 独立技能
├── senior-kotlin-dev/SKILL.md                # Kotlin / KMP 独立技能
├── senior-cpp-dev/SKILL.md                   # C / C++ 独立技能
├── senior-python-dev/SKILL.md                # Python 3.11+ 独立技能
└── senior-software-dev-all-in-one.md         # 单文件合集版（CLAUDE.md / AGENTS.md / .cursorrules）
```
*(若目标工具仅支持单文件规则，可直接复制 `senior-software-dev-all-in-one.md` 作为 `CLAUDE.md`、`AGENTS.md` 或 `.cursorrules`。)*

---

## 快速安装与使用

### 方式一：作为 Claude Code / Cursor 模块化 Skill 安装
```bash
# 克隆仓库到临时目录后，按需软链接主技能或单个语言技能到 ~/.claude/skills/
git clone https://github.com/wanqiuqianqian/wanqiu-advanced-dev-skill.git ~/wanqiu-advanced-dev-skill
ln -s ~/wanqiu-advanced-dev-skill/senior-software-dev ~/.claude/skills/senior-software-dev
```

只用某一种语言时，可单独软链接根目录对应子目录独立安装，不必带上整个仓库：

```bash
# 或按需安装单语言独立技能（如 Rust / Python）：
ln -s ~/wanqiu-advanced-dev-skill/senior-rust-dev ~/.claude/skills/senior-rust-dev
ln -s ~/wanqiu-advanced-dev-skill/senior-python-dev ~/.claude/skills/senior-python-dev
```

### 方式二：运行成功案例进化脚本
```bash
# 检索历史 Rust 相关成功案例
python3 senior-software-dev/scripts/evolve_case.py search --stack rust

# 复用案例后递增命中次数，并检查是否达到升格阈值（hit_count >= 2）
python3 senior-software-dev/scripts/evolve_case.py hit --id CASE-20261226-001
python3 senior-software-dev/scripts/evolve_case.py promote-check
```

---

## 贡献指南（Contributing）

欢迎提交 Issue 与 Pull Request 共同完善跨端案例与工程守则，详见 [CONTRIBUTING.md](CONTRIBUTING.md)（贡献即同意按 CC BY-NC-SA 4.0 发布）：
1. 新增成功案例请严格遵循 `senior-software-dev/references/case-evolution-template.md` 格式，确保已剥离任何密钥、内部域名与敏感数据（`security_sanitized: true`），并附带真实可复现的验证命令。
2. 对核心守则的修改请先在 PR 中说明适用边界与反例，经复核后再合入主规范。

---

## 开源协议（License）

本项目采用 [CC BY-NC-SA 4.0](LICENSE)（署名-非商业性使用-相同方式共享）协议发布，**禁止商用**。

- 你可以自由分享、修改本项目，但必须署名并注明改动；
- **不得用于任何商业目的**（包括销售、付费服务或以商业优势/金钱补偿为主要目的的使用），商业使用须事先取得版权所有者 wanqiuqianqian 的书面许可；
- 修改后的衍生作品必须以相同协议（CC BY-NC-SA 4.0）发布。

协议全文见 [LICENSE](LICENSE)，法律文本见 https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode 。
注：本协议自 1.0.1 起替代此前的 MIT 协议；此前按 MIT 取得的副本仍适用原条款。
