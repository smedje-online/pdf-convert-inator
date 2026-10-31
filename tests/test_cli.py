import sys

import pytest

from md2pdf import cli


@pytest.fixture
def calls(monkeypatch):
    recorded = []

    def fake_convert(source, output=None, template="default"):
        recorded.append((source, output, template))
        return output or source.with_suffix(".pdf")

    monkeypatch.setattr("md2pdf.cli.convert", fake_convert)
    return recorded


def run(monkeypatch, *args):
    """Run main() and return its exit code (0 if it returns normally)."""
    monkeypatch.setattr(sys, "argv", ["md2pdf", *map(str, args)])
    try:
        cli.main()
    except SystemExit as exit_info:
        return exit_info.code or 0
    return 0


def test_single_file_passes_output_through(tmp_path, monkeypatch, calls):
    (tmp_path / "a.md").write_text("x")
    out = tmp_path / "out.pdf"
    assert run(monkeypatch, tmp_path / "a.md", "-o", out) == 0
    assert calls == [((tmp_path / "a.md").resolve(), out, "default")]


def test_glob_converts_each_file(tmp_path, monkeypatch, calls):
    for name in ("a.md", "b.md", "c.txt"):
        (tmp_path / name).write_text("x")
    run(monkeypatch, tmp_path / "*.md")
    assert [c[0].name for c in calls] == ["a.md", "b.md"]
    assert all(c[1] is None for c in calls)


def test_bulk_success_exit_code_zero(tmp_path, monkeypatch, calls):
    for name in ("a.md", "b.md"):
        (tmp_path / name).write_text("x")
    assert run(monkeypatch, tmp_path / "*.md") == 0
    assert len(calls) == 2


def test_output_with_multiple_files_fails(tmp_path, monkeypatch, calls, capsys):
    for name in ("a.md", "b.md"):
        (tmp_path / name).write_text("x")
    assert run(monkeypatch, tmp_path / "*.md", "-o", tmp_path / "o.pdf") == 1
    assert calls == []
    assert "single input" in capsys.readouterr().err


def test_failure_continues_and_exits_1(tmp_path, monkeypatch, capsys):
    for name in ("a.md", "b.md", "c.md"):
        (tmp_path / name).write_text("x")
    done = []

    def fake_convert(source, output=None, template="default"):
        if source.name == "a.md":
            raise RuntimeError("boom")
        done.append(source.name)
        return source.with_suffix(".pdf")

    monkeypatch.setattr("md2pdf.cli.convert", fake_convert)
    assert run(monkeypatch, tmp_path / "*.md") == 1
    assert done == ["b.md", "c.md"]
    assert "boom" in capsys.readouterr().err


def test_no_match_exits_1(tmp_path, monkeypatch, calls, capsys):
    assert run(monkeypatch, tmp_path / "*.md") == 1
    assert calls == []
    assert "No files match" in capsys.readouterr().err
