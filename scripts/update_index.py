#!/usr/bin/env python3
"""Regenerate the README index table from questions/**/*.md front matter.

Idempotent. Rewrites only the text between <!-- INDEX:START --> and <!-- INDEX:END -->.
Usage: python scripts/update_index.py [--root DIR] [--check]
  --check  exit 1 if README would change (does not write).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import ROOT, parse_body, question_files, split_front_matter  # noqa: E402

START = "<!-- INDEX:START -->"
END = "<!-- INDEX:END -->"
HEADER = "| Day | Date | Topic | Question | Status |\n|---|---|---|---|---|"


def esc(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


def first_question_line(body: str, limit: int = 110) -> str:
    _, sections, _ = parse_body(body)
    for line in sections.get("Sawaal", []):
        line = line.strip().lstrip(">").strip()
        if line:
            return line if len(line) <= limit else line[: limit - 1].rstrip() + "…"
    return ""


def build_rows(root: Path) -> list[str]:
    entries = []
    for path in question_files(root):
        fm, body = split_front_matter(path.read_text(encoding="utf-8"))
        if not fm:
            continue
        try:
            day = int(fm.get("day"))
        except (TypeError, ValueError):
            continue
        rel = path.relative_to(root).as_posix()
        entries.append((day, str(fm.get("date", "")), fm, rel, body))
    entries.sort(key=lambda e: (e[0], e[1]), reverse=True)
    rows = []
    for day, date, fm, rel, body in entries:
        q = esc(first_question_line(body)) or "(question)"
        rows.append(
            f"| {day} | {esc(date)} | {esc(fm.get('subtopic', ''))} | [{q}]({rel}) | {esc(fm.get('status', ''))} |"
        )
    return rows


def render(readme: str, rows: list[str]) -> str:
    if START not in readme or END not in readme or readme.index(START) > readme.index(END):
        raise SystemExit(f"README is missing the {START} / {END} markers")
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    table = "\n".join([HEADER, *rows])
    return f"{head}{START}\n{table}\n{END}{tail}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    readme_path = args.root / "README.md"
    old = readme_path.read_text(encoding="utf-8")
    new = render(old, build_rows(args.root))
    if args.check:
        if new != old:
            print("README index is out of date; run scripts/update_index.py")
            return 1
        return 0
    if new != old:
        readme_path.write_text(new, encoding="utf-8")
        print("README index updated")
    else:
        print("README index already up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
