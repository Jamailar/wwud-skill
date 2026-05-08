#!/usr/bin/env python3
"""Append an observed user decision to WWUD's model."""

from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path


DEFAULT_SKILL_DIR = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = DEFAULT_SKILL_DIR / "references" / "user_model.md"


def append_learning(model_path: Path, entry: str) -> None:
    text = model_path.read_text(encoding="utf-8") if model_path.exists() else "# WWUD User Model\n"
    marker = "## Recent Learning Log"
    if marker not in text:
        text = text.rstrip() + f"\n\n{marker}\n\n"
    text = text.replace("- pending bootstrap\n", "")
    text = text.replace("- No explicit WWUD learning events recorded yet. Use `scripts/record_decision.py` after user confirmations, corrections, or approvals.\n", "")
    text = text.rstrip() + "\n" + entry + "\n"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    model_path.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Record a WWUD learning event.")
    parser.add_argument("--decision", required=True, help="Decision context or task.")
    parser.add_argument("--chosen", required=True, help="What the user chose, approved, or corrected toward.")
    parser.add_argument("--rejected", default="", help="What the user rejected or moved away from.")
    parser.add_argument("--principle", required=True, help="Generalized preference to remember.")
    parser.add_argument("--evidence", required=True, help="Source evidence, preferably a concise quote or event summary.")
    parser.add_argument("--confidence", choices=("high", "medium", "low"), default="medium")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    args = parser.parse_args()

    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    rejected = args.rejected if args.rejected else "n/a"
    entry = (
        f"- {now} | confidence={args.confidence} | decision={args.decision} | "
        f"chosen={args.chosen} | rejected={rejected} | principle={args.principle} | evidence={args.evidence}"
    )
    append_learning(args.model.expanduser(), entry)
    print(f"Recorded learning event in {args.model}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
