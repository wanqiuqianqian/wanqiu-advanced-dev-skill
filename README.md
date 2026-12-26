# wanqiu-advanced-dev-skill

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills Standard](https://img.shields.io/badge/Agent%20Skills-Open%20Standard-indigo.svg)](#)
[![Tech Stack](https://img.shields.io/badge/Stack-Rust%20%7C%20Dart%20%2F%20Flutter%20%7C%20Kotlin%20%2F%20KMP-emerald.svg)](#)

> **让 AI 编程助手像资深软件工程师一样思考、排障与持续进化。**  
> 融合 `obra/superpowers`、`anthropics/skills`、`self-improving-agent` 与 `andrej-karpathy-skills` 等 Git 开源社区工程实践，专为 **Rust、Dart/Flutter、Kotlin (Android / KMP)** 全栈与多端开发打造。

---

## 核心特性

1. **模式路由矩阵（Mode Router）**：自动识别 **Lite（局部修改）**、**Full（跨模块/架构开发）** 与 **独立排障协议（Bug/性能/UI 异常）**，避免小改动过度设计或大改动裸奔。
2. **十二阶段独立排障与验证协议**：严格执行「问题接收 → 复现与证据 → 12 维度根因因果链 → 影响面 → 方案对比 → 外科手术式修复 → 6 层测试 → 真机诚实标注 → 最终验收 → 八段式修复报告 → 关联图 → P0–P4 优先级」。
3. **成功案例自动进化引擎（Auto-Evolution Engine）**：采用「三类捕获（`golden-path` / `error-fix` / `user-correction`）→ 脱敏暂存 → 命中统计 → 人工复核升格 → 溯源回滚」闭环，配套零依赖 CLI 脚本 `scripts/evolve_case.py`。
4. **Rust / Flutter / Kotlin 多端实战守则**：涵盖 `flutter_rust_bridge` 精确锁版本与零拷贝、Flutter 约束驱动自适应布局、KMP + SKIE Swift 桥接及桌面/iOS 存储沙盒避坑。
5. **Hooks 确定性硬门禁**：将敏感文件拦截、编辑后自动格式化与交付前测试门禁交给 `.claude/settings.json` 与 Git `pre-commit`，不依赖模型记忆。

---

## 仓库结构

```text
wanqiu-advanced-dev-skill/
├── SKILL.md                                  # 主入口与总规范（Router & Constitution）
├── README.md                                 # 仓库介绍与使用指南
├── LICENSE                                   # MIT 开源协议
├── references/
│   ├── case-evolution-template.md            # SCR 成功案例模板与种子案例库
│   ├── multiplatform-playbook.md             # Rust / Flutter / KMP 多端实战手册
│   ├── hooks-and-automation.md               # Claude Code Hooks 与 Git 钩子指南
│   └── issue-resolution-protocol.md          # 十二阶段独立排障与验证协议
├── scripts/
│   └── evolve_case.py                        # 零依赖案例检索、命中统计与升格检查脚本
└── docs/
    └── senior-software-dev-all-in-one.md     # 单文件完整版（可直接作 CLAUDE.md / AGENTS.md）
```
*(若目标工具仅支持单文件规则，可直接复制 `docs/senior-software-dev-all-in-one.md` 作为 `CLAUDE.md`、`AGENTS.md` 或 `.cursorrules`。)*

---

## 快速安装与使用

### 方式一：作为 Claude Code / Cursor 模块化 Skill 安装
```bash
# 克隆仓库到全局或项目级 skills 目录
git clone https://github.com/QSQ772/wanqiu-advanced-dev-skill.git ~/.claude/skills/wanqiu-advanced-dev-skill
```

### 方式二：运行成功案例进化脚本
```bash
# 检索历史 Rust 相关成功案例
python3 scripts/evolve_case.py search --stack rust

# 复用案例后递增命中次数，并检查是否达到升格阈值（hit_count >= 2）
python3 scripts/evolve_case.py hit --id CASE-20261226-001
python3 scripts/evolve_case.py promote-check
```

---

## 贡献指南（Contributing）

欢迎提交 Issue 与 Pull Request 共同完善跨端案例与工程守则：
1. 新增成功案例请严格遵循 `references/case-evolution-template.md` 格式，确保已剥离任何密钥、内部域名与敏感数据（`security_sanitized: true`），并附带真实可复现的验证命令。
2. 对核心守则的修改请先在 PR 中说明适用边界与反例，经复核后再合入主规范。

---

## 开源协议（License）

本项目基于 [MIT License](LICENSE) 开源。你可以自由使用、修改、分发及用于个人或商业项目，仅需保留原版权声明与许可声明。
