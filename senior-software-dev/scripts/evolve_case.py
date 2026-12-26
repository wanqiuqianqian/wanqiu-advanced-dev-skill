#!/usr/bin/env python3
"""成功案例自动进化 CLI（零依赖，纯 Python 3 标准库）。

直接读写 references/case-evolution-template.md 中的种子/沉淀案例：
  search        按技术栈与关键词检索历史成功案例
  hit           复用案例后递增 hit_count，并检查升格阈值
  promote-check 检查 hit_count >= 2 且仍为 active 的待升格案例
  add           录入新成功案例（自动生成 CASE-YYYYMMDD-NNN 编号）
  deprecate     标记案例废弃（规则过期或被新版替代）

升格本身必须经人工复核，本脚本只做统计与提示，绝不自动改写正式规则。
"""

import argparse
import re
import sys
from datetime import date
from pathlib import Path

PROMOTE_THRESHOLD = 2
BUCKETS = ("golden-path", "error-fix", "user-correction")
CASE_HEADING = re.compile(r"^### `(CASE-\d{8}-\d{3})` · (.+)$", re.MULTILINE)


def default_case_file() -> Path:
    return Path(__file__).resolve().parent.parent / "references" / "case-evolution-template.md"


def load_blocks(text: str):
    """Split the case file into (prefix, [(case_id, title, block_text), ...])."""
    matches = list(CASE_HEADING.finditer(text))
    if not matches:
        return text, []
    prefix = text[: matches[0].start()]
    blocks = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        blocks.append([m.group(1), m.group(2).strip(), text[m.start() : end]])
    return prefix, blocks


def field(block: str, name: str) -> str:
    m = re.search(rf"\*\*{name}\*\*:\s*`([^`]*)`", block)
    return m.group(1).strip() if m else ""


def hit_count(block: str) -> int:
    raw = field(block, "hit_count")
    return int(raw) if raw.isdigit() else 0


def save(path: Path, prefix: str, blocks) -> None:
    path.write_text(prefix + "".join(b[2] for b in blocks), encoding="utf-8")


def find(blocks, case_id: str):
    for b in blocks:
        if b[0] == case_id:
            return b
    return None


def cmd_search(args) -> int:
    text = args.file.read_text(encoding="utf-8")
    _, blocks = load_blocks(text)
    found = 0
    for case_id, title, block in blocks:
        if args.stack and args.stack.lower() not in field(block, "stack").lower():
            continue
        if args.query and args.query.lower() not in (title + block).lower():
            continue
        found += 1
        print(
            f"{case_id} · {title}\n"
            f"  bucket={field(block, 'bucket')} stack={field(block, 'stack')} "
            f"status={field(block, 'status')} hit_count={hit_count(block)}"
        )
    print(f"共 {found} 条匹配案例。")
    return 0


def cmd_hit(args) -> int:
    text = args.file.read_text(encoding="utf-8")
    prefix, blocks = load_blocks(text)
    block = find(blocks, args.id)
    if block is None:
        print(f"未找到案例 {args.id}", file=sys.stderr)
        return 1
    new_count = hit_count(block[2]) + 1
    block[2] = re.sub(
        r"(\*\*hit_count\*\*:\s*`)\d+(`)",
        rf"\g<1>{new_count}\g<2>",
        block[2],
        count=1,
    )
    save(args.file, prefix, blocks)
    print(f"{args.id} hit_count -> {new_count}")
    if new_count >= PROMOTE_THRESHOLD and field(block[2], "status") == "active":
        print("已达到升格阈值（hit_count >= 2），请人工复核后升格，勿自动改写正式规则。")
    return 0


def cmd_promote_check(args) -> int:
    text = args.file.read_text(encoding="utf-8")
    _, blocks = load_blocks(text)
    ready = [
        b for b in blocks
        if hit_count(b[2]) >= PROMOTE_THRESHOLD and field(b[2], "status") == "active"
    ]
    for case_id, title, block in ready:
        print(f"{case_id} · {title}（hit_count={hit_count(block)}）待人工复核升格")
    print(f"共 {len(ready)} 条达到升格阈值。")
    return 0


def cmd_add(args) -> int:
    if args.bucket not in BUCKETS:
        print(f"bucket 必须是 {' / '.join(BUCKETS)} 之一", file=sys.stderr)
        return 1
    text = args.file.read_text(encoding="utf-8")
    prefix, blocks = load_blocks(text)
    today = date.today().strftime("%Y%m%d")
    seqs = [int(b[0].rsplit("-", 1)[1]) for b in blocks if b[0].startswith(f"CASE-{today}-")]
    case_id = f"CASE-{today}-{(max(seqs) + 1) if seqs else 1:03d}"
    stack = ", ".join(s.strip() for s in args.stack.split(",") if s.strip())
    block = (
        f"### `{case_id}` · {args.title}\n"
        f"- **bucket**: `{args.bucket}` · **stack**: `[{stack}]` · "
        f"**status**: `active` · **hit_count**: `1` · **security_sanitized**: `true`\n"
        f"- **问题指纹**：{args.symptom}\n"
        f"- **根因分析**：{args.root_cause}\n"
        f"- **已验证解法**：{args.solution}\n"
        f"- **确定性验证命令**：`{args.verify}`\n\n---\n\n"
    )
    if blocks and not blocks[-1][2].endswith("\n"):
        blocks[-1][2] += "\n"
    blocks.append([case_id, args.title, block])
    save(args.file, prefix, blocks)
    print(f"已录入 {case_id}（status=active，hit_count=1，待命中统计与人工复核）")
    return 0


def cmd_deprecate(args) -> int:
    text = args.file.read_text(encoding="utf-8")
    prefix, blocks = load_blocks(text)
    block = find(blocks, args.id)
    if block is None:
        print(f"未找到案例 {args.id}", file=sys.stderr)
        return 1
    block[2] = re.sub(
        r"(\*\*status\*\*:\s*`)active(`)", r"\g<1>deprecated\g<2>", block[2], count=1
    )
    block[2] = block[2].rstrip() + f"\n- **废弃原因**：{args.reason}\n\n---\n\n"
    save(args.file, prefix, blocks)
    print(f"{args.id} 已标记 deprecated：{args.reason}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="成功案例自动进化 CLI")
    parser.add_argument("--file", type=Path, default=default_case_file(),
                        help="案例库文件（默认 references/case-evolution-template.md）")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("search", help="按技术栈与关键词检索案例")
    p.add_argument("--stack", default="")
    p.add_argument("--query", default="")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("hit", help="递增案例 hit_count")
    p.add_argument("--id", required=True)
    p.set_defaults(func=cmd_hit)

    p = sub.add_parser("promote-check", help="检查达到升格阈值的案例")
    p.set_defaults(func=cmd_promote_check)

    p = sub.add_parser("add", help="录入新成功案例")
    p.add_argument("--title", required=True)
    p.add_argument("--bucket", required=True)
    p.add_argument("--stack", required=True, help="逗号分隔，如 rust,flutter,ffi")
    p.add_argument("--symptom", required=True)
    p.add_argument("--root-cause", required=True)
    p.add_argument("--solution", required=True)
    p.add_argument("--verify", required=True)
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("deprecate", help="标记案例废弃")
    p.add_argument("--id", required=True)
    p.add_argument("--reason", required=True)
    p.set_defaults(func=cmd_deprecate)

    args = parser.parse_args()
    if not args.file.exists():
        print(f"案例库文件不存在：{args.file}", file=sys.stderr)
        return 1
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
