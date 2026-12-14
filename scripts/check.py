#!/usr/bin/env python3
"""Validate question / example / mock markdown files. Exit non-zero on any failure.

Usage: python scripts/check.py [--root DIR] [FILE ...]
With no files: checks examples/*.md, mocks/*.md and questions/**/*.md (when present),
plus state.json and topics.yaml.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import (  # noqa: E402
    ALLOWED_DIFFICULTY, ALLOWED_STATUS, REQUIRED_KEYS, ROOT, SECTIONS,
    parse_body, split_front_matter,
)

MOCK_KEYS = ["date", "topic_ids"]
MOCK_SECTIONS = [f"Sawaal {i}" for i in range(1, 6)] + ["Score"]
QUESTION_PATH_RE = re.compile(r"questions/(\d{4})/(\d{2})-(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
STATE_KEYS = {"day", "topic_index", "streak", "last_asked", "last_answered"}


def _valid_date(v) -> bool:
    if isinstance(v, date):
        return True
    try:
        date.fromisoformat(str(v))
        return re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(v)) is not None
    except ValueError:
        return False


def _check_sections(headings, expected, errs):
    if headings != expected:
        missing = [h for h in expected if h not in headings]
        extra = [h for h in headings if h not in expected]
        if missing:
            errs.append(f"missing sections: {missing}")
        if extra:
            errs.append(f"unexpected sections: {extra}")
        if not missing and not extra:
            errs.append(f"sections out of order or duplicated: {headings}")


def check_question(path: Path, text: str, enforce_path: bool = False) -> list[str]:
    errs: list[str] = []
    fm, body = split_front_matter(text)
    if fm is None:
        return ["missing or invalid YAML front matter"]
    for k in REQUIRED_KEYS:
        if k not in fm:
            errs.append(f"front matter missing key: {k}")
    if "status" in fm and fm["status"] not in ALLOWED_STATUS:
        errs.append(f"invalid status {fm['status']!r}; allowed {sorted(ALLOWED_STATUS)}")
    if "difficulty" in fm and fm["difficulty"] not in ALLOWED_DIFFICULTY:
        errs.append(f"invalid difficulty {fm['difficulty']!r}; allowed {sorted(ALLOWED_DIFFICULTY)}")
    if "day" in fm and (isinstance(fm["day"], bool) or not isinstance(fm["day"], int) or fm["day"] < 0):
        errs.append("day must be a non-negative integer")
    if "date" in fm and not _valid_date(fm["date"]):
        errs.append(f"date must be YYYY-MM-DD, got {fm['date']!r}")
    if enforce_path:
        m = QUESTION_PATH_RE.search(path.as_posix())
        if not m:
            errs.append("path must look like questions/YYYY/MM-DD-<slug>.md")
        elif "date" in fm and _valid_date(fm["date"]) and str(fm["date"]) != f"{m[1]}-{m[2]}-{m[3]}":
            errs.append(f"filename date {m[1]}-{m[2]}-{m[3]} != front matter date {fm['date']}")

    headings, sections, blocks = parse_body(body)
    _check_sections(headings, SECTIONS, errs)
    if not any(sec == "Diagram" and lang == "mermaid" and code.strip() for sec, lang, code in blocks):
        errs.append("Diagram section needs a non-empty ```mermaid block")
    py = [(i, code) for i, (sec, lang, code) in enumerate(blocks) if lang in ("python", "py")]
    if not any(blocks[i][0] == "Code" for i, _ in py):
        errs.append("Code section needs a ```python block")
    for n, (_, code) in enumerate(py, 1):
        try:
            compile(code, f"{path.name}:python-block-{n}", "exec")
        except SyntaxError as e:
            errs.append(f"python block {n} does not compile: {e.msg} (line {e.lineno})")
    return errs


def check_mock(path: Path, text: str) -> list[str]:
    errs: list[str] = []
    fm, body = split_front_matter(text)
    if fm is None:
        return ["missing or invalid YAML front matter"]
    for k in MOCK_KEYS:
        if k not in fm:
            errs.append(f"front matter missing key: {k}")
    if "date" in fm and not _valid_date(fm["date"]):
        errs.append(f"date must be YYYY-MM-DD, got {fm['date']!r}")
    if "topic_ids" in fm and not isinstance(fm["topic_ids"], list):
        errs.append("topic_ids must be a list")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", path.name) and "date" in fm and str(fm["date"]) != path.stem:
        errs.append(f"filename date {path.stem} != front matter date {fm['date']}")
    headings, _, blocks = parse_body(body)
    _check_sections(headings, MOCK_SECTIONS, errs)
    for n, (_, lang, code) in enumerate(b for b in blocks if b[1] in ("python", "py")):
        try:
            compile(code, f"{path.name}:python-block-{n + 1}", "exec")
        except SyntaxError as e:
            errs.append(f"python block {n + 1} does not compile: {e.msg} (line {e.lineno})")
    return errs


def check_state(root: Path) -> list[str]:
    errs = []
    p = root / "state.json"
    if not p.exists():
        return ["state.json missing"]
    try:
        s = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        return [f"state.json invalid JSON: {e}"]
    if set(s) != STATE_KEYS:
        errs.append(f"state.json keys must be {sorted(STATE_KEYS)}, got {sorted(s)}")
    for k in ("day", "topic_index", "streak"):
        if not isinstance(s.get(k), int) or isinstance(s.get(k), bool) or s[k] < 0:
            errs.append(f"state.json {k} must be a non-negative integer")
    for k in ("last_asked", "last_answered"):
        if s.get(k) is not None and not _valid_date(s[k]):
            errs.append(f"state.json {k} must be null or YYYY-MM-DD")
    return errs


def check_topics(root: Path) -> list[str]:
    p = root / "topics.yaml"
    if not p.exists():
        return ["topics.yaml missing"]
    try:
        data = yaml.safe_load(p.read_text())
    except yaml.YAMLError as e:
        return [f"topics.yaml invalid YAML: {e}"]
    topics = (data or {}).get("topics") if isinstance(data, dict) else None
    if not isinstance(topics, list) or not topics:
        return ["topics.yaml needs a non-empty 'topics' list"]
    errs, seen = [], set()
    for i, t in enumerate(topics):
        if not isinstance(t, dict) or set(t) != {"id", "bucket", "subtopic", "difficulty"}:
            errs.append(f"topics[{i}] must have exactly id, bucket, subtopic, difficulty")
            continue
        if t["id"] in seen:
            errs.append(f"topics[{i}] duplicate id {t['id']}")
        seen.add(t["id"])
        if t["difficulty"] not in ALLOWED_DIFFICULTY:
            errs.append(f"topics[{i}] invalid difficulty {t['difficulty']!r}")
    return errs


def collect(root: Path) -> list[tuple[str, Path]]:
    files: list[tuple[str, Path]] = []
    for sub, kind in (("examples", "example"), ("mocks", "mock")):
        d = root / sub
        if d.is_dir():
            files += [(kind, p) for p in sorted(d.glob("*.md")) if p.name.lower() != "readme.md"]
    q = root / "questions"
    if q.is_dir():
        files += [("question", p) for p in sorted(q.glob("**/*.md"))]
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("files", nargs="*", type=Path)
    args = ap.parse_args(argv)
    root = args.root.resolve()
    failures = 0

    def report(label, errs):
        nonlocal failures
        if errs:
            failures += 1
            print(f"FAIL {label}")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"ok   {label}")

    if args.files:
        targets = []
        for f in args.files:
            rp = f.resolve()
            kind = "mock" if "mocks" in rp.parts else "question" if "questions" in rp.parts else "example"
            targets.append((kind, rp))
    else:
        targets = collect(root)
        report("state.json", check_state(root))
        report("topics.yaml", check_topics(root))

    days: dict[int, Path] = {}
    for kind, p in targets:
        text = p.read_text(encoding="utf-8")
        label = p.relative_to(root).as_posix() if p.is_relative_to(root) else str(p)
        errs = check_mock(p, text) if kind == "mock" else check_question(p, text, enforce_path=(kind == "question"))
        if kind == "question":
            fm, _ = split_front_matter(text)
            d = (fm or {}).get("day")
            if isinstance(d, int):
                if d in days:
                    errs.append(f"duplicate day {d} (also {days[d].name})")
                days[d] = p
        report(label, errs)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
