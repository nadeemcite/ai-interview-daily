import re
import shutil
import subprocess
import sys
from pathlib import Path

import check
from lib import SECTIONS

REPO = Path(__file__).resolve().parent.parent
GOOD = (REPO / "examples" / "sample-question.md").read_text()


def errs(text, enforce_path=False, name="questions/2026/01-01-x.md"):
    return check.check_question(Path(name), text, enforce_path)


def test_example_passes():
    assert errs(GOOD) == []


def test_template_sections_match():
    text = (REPO / "templates" / "question.md").read_text()
    headings = re.findall(r"^## (.+)$", text, re.M)
    assert headings == SECTIONS


def test_missing_front_matter():
    assert errs("## Sawaal\n") == ["missing or invalid YAML front matter"]


def test_missing_key_and_bad_enums():
    bad = GOOD.replace("topic_id: rag-chunk-size\n", "").replace("status: answered", "status: done").replace(
        "difficulty: medium", "difficulty: extreme"
    )
    out = "\n".join(errs(bad))
    assert "missing key: topic_id" in out
    assert "invalid status" in out
    assert "invalid difficulty" in out


def test_missing_section():
    bad = GOOD.replace("## Analogy", "## Something else")
    out = "\n".join(errs(bad))
    assert "missing sections: ['Analogy']" in out


def test_wrong_order():
    bad = GOOD.replace("## Hint", "## TMP").replace("## Analogy", "## Hint").replace("## TMP", "## Analogy")
    assert any("out of order" in e for e in errs(bad))


def test_no_mermaid():
    bad = GOOD.replace("```mermaid", "```text")
    assert any("mermaid" in e for e in errs(bad))


def test_python_syntax_error():
    bad = GOOD.replace("def chunk(words, size, overlap):", "def chunk(words, size, overlap)")
    assert any("does not compile" in e for e in errs(bad))


def test_python_not_executed(tmp_path):
    bad = GOOD.replace('print("', 'raise SystemExit("boom"); print("', 1) if 'print("' in GOOD else GOOD
    assert not any("compile" in e for e in errs(bad))


def test_heading_inside_code_fence_ignored():
    text = GOOD.replace('print(f"size', 'print("## Not a heading"); print(f"size', 1)
    assert errs(text) == []


def test_path_and_date_mismatch():
    out = errs(GOOD, enforce_path=True, name="questions/2026/05-05-x.md")
    assert any("filename date" in e for e in out)
    assert errs(GOOD, enforce_path=True, name="questions/2026/01-01-x.md") == []
    assert any("path must look like" in e for e in errs(GOOD, True, "questions/bad.md"))


def make_repo(tmp_path):
    shutil.copy(REPO / "state.json", tmp_path / "state.json")
    shutil.copy(REPO / "topics.yaml", tmp_path / "topics.yaml")
    return tmp_path


def run(root):
    return subprocess.run([sys.executable, str(REPO / "scripts" / "check.py"), "--root", str(root)],
                          capture_output=True, text=True)


def test_cli_repo_passes():
    r = run(REPO)
    assert r.returncode == 0, r.stdout


def test_cli_zero_questions_ok(tmp_path):
    assert run(make_repo(tmp_path)).returncode == 0


def test_cli_fails_on_bad_question(tmp_path):
    root = make_repo(tmp_path)
    q = root / "questions" / "2026"
    q.mkdir(parents=True)
    (q / "01-01-x.md").write_text(GOOD.replace("## Code", "## Kode"))
    r = run(root)
    assert r.returncode == 1 and "FAIL" in r.stdout


def test_cli_duplicate_day(tmp_path):
    root = make_repo(tmp_path)
    q = root / "questions" / "2026"
    q.mkdir(parents=True)
    (q / "01-01-x.md").write_text(GOOD)
    (q / "01-01-y.md").write_text(GOOD)
    assert "duplicate day" in run(root).stdout


def test_mock_template_ok_and_bad():
    text = (REPO / "templates" / "mock.md").read_text().replace("YYYY-MM-DD", "2026-12-20")
    assert check.check_mock(Path("mocks/2026-12-20.md"), text) == []
    bad = text.replace("## Score", "## Marks")
    assert any("missing sections" in e for e in check.check_mock(Path("mocks/2026-12-20.md"), bad))


def test_state_and_topics(tmp_path):
    assert check.check_state(REPO) == []
    assert check.check_topics(REPO) == []
    (tmp_path / "state.json").write_text('{"day": -1}')
    assert check.check_state(tmp_path)
    (tmp_path / "topics.yaml").write_text("topics:\n  - id: a\n")
    assert check.check_topics(tmp_path)
