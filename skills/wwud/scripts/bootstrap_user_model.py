#!/usr/bin/env python3
"""Bootstrap WWUD's user model from local Codex memory files.

This script is intentionally conservative: it summarizes explicit preference-like
lines and known stable patterns from memory files, then writes a compact model.
It does not require network access or external packages.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
from pathlib import Path


HOME = Path.home()
DEFAULT_MEMORY_DIR = HOME / ".codex" / "memories"
DEFAULT_SKILL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = DEFAULT_SKILL_DIR / "references" / "user_model.md"

PREFERENCE_PATTERNS = [
    re.compile(r"^\s*-\s*(?:当用户|用户|如果用户|发布请求|roadmap|诊断类|改|新增|所有|严格|默认|但如果).{8,220}$"),
    re.compile(r"^\s*-\s*(?:Prefer|Default|Always|Never|Do not|Use|When).{8,220}$", re.I),
]

SECTION_HINTS = {
    "Style Preferences": ("UI", "文案", "输出", "style", "design", "解释性文字", "直觉"),
    "Engineering Preferences": ("代码", "repo", "commit", "Atomic", "验证", "测试", "logs", "架构", "tool", "IPC", "runtime"),
    "Automation Policy": ("自动化", "审批", "选择", "decision", "approval", "执行", "continue", "完成"),
}


def iter_candidate_files(memory_dir: Path) -> list[Path]:
    paths: list[Path] = []
    for name in ("memory_summary.md", "MEMORY.md"):
        p = memory_dir / name
        if p.exists():
            paths.append(p)
    rollout_dir = memory_dir / "rollout_summaries"
    if rollout_dir.exists():
        summaries = sorted(
            rollout_dir.glob("*.md"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        paths.extend(summaries[:40])
    return paths


def extract_preference_lines(path: Path, max_lines: int = 250) -> list[str]:
    out: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return out
    for line in lines:
        compact = re.sub(r"\s+", " ", line).strip()
        compact = re.sub(r"^\s*[-*]\s+", "", compact)
        if not compact:
            continue
        if any(pattern.search(compact) for pattern in PREFERENCE_PATTERNS):
            out.append(compact)
        if len(out) >= max_lines:
            break
    return out


def dedupe(lines: list[str], limit: int) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for line in lines:
        key = re.sub(r"[`*_#>\- ]+", "", line.lower())[:160]
        if key in seen:
            continue
        seen.add(key)
        result.append(line)
        if len(result) >= limit:
            break
    return result


def classify(lines: list[str]) -> dict[str, list[str]]:
    buckets = {key: [] for key in SECTION_HINTS}
    buckets["Operating Principles"] = []
    buckets["Decision Patterns"] = []
    for line in lines:
        placed = False
        for section, hints in SECTION_HINTS.items():
            if any(hint.lower() in line.lower() for hint in hints):
                buckets[section].append(line)
                placed = True
                break
        if not placed:
            if any(word in line for word in ("默认", "prefer", "要求", "纠正", "scope", "范围")):
                buckets["Operating Principles"].append(line)
            else:
                buckets["Decision Patterns"].append(line)
    return {key: dedupe(value, 18) for key, value in buckets.items()}


def bullet_lines(lines: list[str]) -> str:
    if not lines:
        return "- no strong evidence found yet"
    return "\n".join(f"- {line}" for line in lines)


def build_model(memory_dir: Path, output: Path) -> str:
    sources = iter_candidate_files(memory_dir)
    all_lines: list[str] = []
    source_counts: list[str] = []
    for source in sources:
        lines = extract_preference_lines(source)
        if lines:
            source_counts.append(f"- {source}: {len(lines)} candidate lines")
            all_lines.extend(lines)

    all_lines = dedupe(all_lines, 160)
    buckets = classify(all_lines)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    source_summary = "\n".join(source_counts[:30]) if source_counts else "- no memory files found"

    return f"""# WWUD User Model

## Model Metadata

- status: bootstrapped
- generated_at: {now}
- memory_dir: {memory_dir}
- output: {output}
- scanned_sources:
{source_summary}
- blind_spots: This is a local-memory bootstrap. Treat it as evidence, not authorization. Refresh after major user corrections or new workflows.

## Operating Principles

- Prefer the latest explicit user instruction over this model.
- Prefer concrete evidence over inferred personality.
- Escalate restricted or high-impact choices.
{bullet_lines(buckets["Operating Principles"])}

## Style Preferences

{bullet_lines(buckets["Style Preferences"])}

## Engineering Preferences

{bullet_lines(buckets["Engineering Preferences"])}

## Automation Policy

- Decide routine reversible choices when confidence is medium or high.
- Decide material reversible choices only when confidence is high and evidence is explicit.
- Escalate restricted choices: irreversible, external, financial, credential, deletion, legal, compliance, privacy-sensitive, or hard-to-undo decisions.
{bullet_lines(buckets["Automation Policy"])}

## Decision Patterns

{bullet_lines(buckets["Decision Patterns"])}

## Recent Learning Log

- No explicit WWUD learning events recorded yet. Use `scripts/record_decision.py` after user confirmations, corrections, or approvals.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap WWUD user model from local Codex memory.")
    parser.add_argument("--memory-dir", type=Path, default=DEFAULT_MEMORY_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    model = build_model(args.memory_dir.expanduser(), args.output.expanduser())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(model, encoding="utf-8")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
