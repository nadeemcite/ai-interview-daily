import shutil
from pathlib import Path

import update_index

REPO = Path(__file__).resolve().parent.parent
GOOD = (REPO / "examples" / "sample-question.md").read_text()
README = (REPO / "README.md").read_text()


def setup(tmp_path):
    (tmp_path / "README.md").write_text(README)
    return tmp_path


def add(root, day, date, status="answered", name=None, sawaal=None):
    mm_dd = date[5:]
    text = GOOD.replace("day: 0", f"day: {day}").replace('date: "2026-01-01"', f'date: "{date}"')
    text = text.replace("status: answered", f"status: {status}")
    if sawaal:
        text = text.replace("Tumhare RAG system mein", sawaal)
    d = root / "questions" / date[:4]
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{mm_dd}-{name or 'rag-chunk-size'}.md").write_text(text)


def table(root):
    t = (root / "README.md").read_text()
    return t.split(update_index.START)[1].split(update_index.END)[0].strip().splitlines()


def test_zero_files(tmp_path):
    root = setup(tmp_path)
    assert update_index.main(["--root", str(root)]) == 0
    assert table(root) == update_index.HEADER.splitlines()


def test_newest_first_and_columns(tmp_path):
    root = setup(tmp_path)
    add(root, 1, "2026-12-15", name="a")
    add(root, 3, "2026-12-17", status="missed", name="c")
    add(root, 2, "2026-12-16", status="asked", name="b")
    update_index.main(["--root", str(root)])
    rows = table(root)[2:]
    assert [r.split("|")[1].strip() for r in rows] == ["3", "2", "1"]
    assert "| 2026-12-17 | Chunk size and overlap tradeoffs |" in rows[0]
    assert "(questions/2026/12-17-c.md)" in rows[0] and rows[0].endswith("| missed |")


def test_idempotent(tmp_path):
    root = setup(tmp_path)
    add(root, 1, "2026-12-15")
    update_index.main(["--root", str(root)])
    first = (root / "README.md").read_text()
    update_index.main(["--root", str(root)])
    assert (root / "README.md").read_text() == first
    assert update_index.main(["--root", str(root), "--check"]) == 0


def test_check_flag_detects_stale(tmp_path):
    root = setup(tmp_path)
    add(root, 1, "2026-12-15")
    assert update_index.main(["--root", str(root), "--check"]) == 1


def test_preserves_surrounding_text(tmp_path):
    root = setup(tmp_path)
    add(root, 1, "2026-12-15")
    update_index.main(["--root", str(root)])
    out = (root / "README.md").read_text()
    assert out.startswith(README.split(update_index.START)[0])
    assert out.endswith(README.split(update_index.END)[1])


def test_pipe_escaped(tmp_path):
    root = setup(tmp_path)
    add(root, 1, "2026-12-15", sawaal="A | B alag hain; tumhare RAG system mein")
    update_index.main(["--root", str(root)])
    assert "A \\| B" in table(root)[2]


def test_ignores_examples_dir_and_bad_files(tmp_path):
    root = setup(tmp_path)
    shutil.copytree(REPO / "examples", root / "examples")
    (root / "questions").mkdir()
    (root / "questions" / "junk.md").write_text("no front matter")
    update_index.main(["--root", str(root)])
    assert table(root) == update_index.HEADER.splitlines()


def test_missing_markers(tmp_path):
    (tmp_path / "README.md").write_text("no markers")
    try:
        update_index.main(["--root", str(tmp_path)])
    except SystemExit as e:
        assert "markers" in str(e)
    else:
        raise AssertionError("expected SystemExit")
