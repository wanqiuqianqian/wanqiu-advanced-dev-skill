# 自动化 Hooks 与案例进化脚本指南 (`hooks-and-automation.md`)

> 把“永远遵守”的硬门禁交给确定性工具链（Hooks），把“成功经验沉淀与检索”交给 `scripts/evolve_case.py`，避免依赖模型记忆。

---

## 1. Claude Code / AI 助手 Hooks 配置（`.claude/settings.json`）

将以下配置合并到项目根目录的 `.claude/settings.json` 中，实现**敏感文件拦截 + 编辑后自动格式化 + 交付前强制验证**：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Read|Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -c \"import json,sys; p=json.load(sys.stdin).get('tool_input',{}).get('file_path',''); blocked=('.env','id_rsa','.keystore','migrations/'); sys.exit(2 if any(b in p for b in blocked) else 0)\""
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -c \"import json,subprocess,sys; p=json.load(sys.stdin).get('tool_input',{}).get('file_path','');\nif p.endswith('.rs'): subprocess.run(['rustfmt', p], check=False)\nelif p.endswith('.dart'): subprocess.run(['dart', 'format', p], check=False)\nelif p.endswith('.py'): subprocess.run(['ruff', 'format', p], check=False)\nelif p.endswith(('.c','.cpp','.cc','.h','.hpp')): subprocess.run(['clang-format', '-i', p], check=False)\nelif p.endswith('.kt') or p.endswith('.kts'): subprocess.run(['./gradlew', 'ktlintFormat', '--quiet'], check=False)\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash -c 'set -e; [ -f Cargo.toml ] && cargo clippy --all-targets -- -D warnings && cargo test --quiet; [ -f pubspec.yaml ] && flutter analyze --fatal-infos && flutter test; ([ -f build.gradle.kts ] || [ -f build.gradle ]) && ./gradlew ktlintCheck detekt test --quiet; [ -f CMakeLists.txt ] && [ -d build-asan ] && cmake --build build-asan && ctest --test-dir build-asan --output-on-failure; [ -f pyproject.toml ] && uv run ruff format --check && uv run ruff check && uv run pytest -q; true'"
          }
        ]
      }
    ]
  }
}
```

---

## 2. Git `pre-commit` 兜底脚本（`.git/hooks/pre-commit`）

团队协作时，将相同门禁同步到 Git 本地钩子，确保人类与 AI 提交受同一标准约束：

```bash
#!/usr/bin/env bash
set -euo pipefail

if [ -f "Cargo.toml" ]; then
  cargo fmt --all -- --check
  cargo clippy --all-targets --all-features -- -D warnings
  cargo test --all-targets
fi

if [ -f "pubspec.yaml" ]; then
  dart format --output=none --set-exit-if-changed .
  flutter analyze --fatal-infos
  flutter test
fi

if [ -f "build.gradle.kts" ] || [ -f "build.gradle" ]; then
  ./gradlew ktlintCheck detekt test
fi

if [ -f "CMakeLists.txt" ] && [ -d "build-asan" ]; then
  cmake --build build-asan
  ctest --test-dir build-asan --output-on-failure
fi

if [ -f "pyproject.toml" ]; then
  uv run ruff format --check
  uv run ruff check
  uv run pytest
fi
```

---

## 3. 成功案例自动进化 CLI（`scripts/evolve_case.py`）

无外部依赖（纯 Python 3 标准库），直接读写 `references/case-evolution-template.md`：

### 3.1 常用命令

```bash
# 1. 任务开始前按技术栈或关键词检索历史成功案例
python3 scripts/evolve_case.py search --stack rust --query "select"

# 2. 复用某案例并确认有效后，递增命中次数（hit_count）
python3 scripts/evolve_case.py hit --id CASE-20261226-001

# 3. 检查哪些案例已达到升格阈值（hit_count >= 2 且仍为 active）
python3 scripts/evolve_case.py promote-check

# 4. 录入新的成功案例（自动生成 CASE-YYYYMMDD-NNN 编号并校验必填字段）
python3 scripts/evolve_case.py add \
  --title "Rust FFI 零拷贝传递大数组避免主线程卡顿" \
  --bucket golden-path \
  --stack rust,flutter,ffi \
  --symptom "Dart 侧接收大块二进制数据时帧率掉至 30fps" \
  --root-cause "JSON 序列化大数组导致主 Isolate 阻塞与频繁 GC" \
  --solution "改用 flutter_rust_bridge Vec<u8> -> Uint8List 零拷贝传递并锁定精确版本" \
  --verify "cargo test --workspace && flutter test"

# 5. 工具链升级或规则过期时标记废弃
python3 scripts/evolve_case.py deprecate --id CASE-20261226-001 --reason "已升格或被新版 API 替代"
```
