"""Shared helpers for update_index.py and check.py (stdlib + pyyaml)."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_KEYS = ["day", "date", "topic_id", "bucket", "subtopic", "difficulty", "status"]
ALLOWED_STATUS = {"asked", "answered", "missed"}
ALLOWED_DIFFICULTY = {"easy", "medium", "hard"}
SECTIONS = [
    "Sawaal",
    "Hint",
    "Model answer",
    "Analogy",
    "Diagram",
    "Code",
    "Interview me kaise bolein",
    "Nadeem ka jawab",
    "Feedback",
]
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)")


def split_front_matter(text: str) -> tuple[dict | None, str]:
    """Return (front_matter_dict, body). front_matter is None if missing/invalid."""
    text = text.lstrip("\ufeff")
    m = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", text, re.S)
    if not m:
        return None, text
    try:
        data = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return None, text[m.end():]
    if not isinstance(data, dict):
        return None, text[m.end():]
    return data, text[m.end():]


def parse_body(body: str):
    """Walk the body, ignoring fenced content for headings.

    Returns (headings, sections, code_blocks):
      headings: list of H2 titles in order
      sections: dict title -> list of lines
      code_blocks: list of (section_title, lang, code)
    """
    headings: list[str] = []
    sections: dict[str, list[str]] = {}
    blocks: list[tuple[str | None, str, str]] = []
    current: str | None = None
    fence: str | None = None
    lang = ""
    buf: list[str] = []
    for line in body.splitlines():
        fm = FENCE_RE.match(line)
        if fence is None:
            if fm:
                fence, lang, buf = fm.group(1), fm.group(2).lower(), []
                if current is not None:
                    sections[current].append(line)
                continue
            h = re.match(r"^##\s+(.+?)\s*$", line)
            if h and not line.startswith("###"):
                current = h.group(1)
                headings.append(current)
                sections.setdefault(current, [])
                continue
            if current is not None:
                sections[current].append(line)
        else:
            if fm and fm.group(1)[0] == fence[0] and len(fm.group(1)) >= len(fence) and not fm.group(2):
                blocks.append((current, lang, "\n".join(buf)))
                fence = None
            else:
                buf.append(line)
            if current is not None:
                sections[current].append(line)
    return headings, sections, blocks


def question_files(root: Path = ROOT) -> list[Path]:
    qdir = root / "questions"
    return sorted(qdir.glob("**/*.md")) if qdir.is_dir() else []
