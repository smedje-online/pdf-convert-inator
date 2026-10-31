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


def make_tree(root, *names):
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")


def test_output_dir_relative_is_per_source_directory(
    tmp_path, monkeypatch, calls
):
    make_tree(tmp_path, "a/x.md", "b/y.md")
    other = tmp_path / "elsewhere"
    other.mkdir()
    monkeypatch.chdir(other)
    assert run(monkeypatch, tmp_path / "*" / "*.md", "--output-dir", "pdf") == 0
    root = tmp_path.resolve()
    assert [c[1] for c in calls] == [
        root / "a" / "pdf" / "x.pdf",
        root / "b" / "pdf" / "y.pdf",
    ]


def test_output_dir_absolute_is_used_directly(tmp_path, monkeypatch, calls):
    make_tree(tmp_path, "a/x.md", "b/y.md")
    target = tmp_path / "out"
    assert run(
        monkeypatch, tmp_path / "*" / "*.md", "--output-dir", target
    ) == 0
    assert [c[1] for c in calls] == [
        target.resolve() / "x.pdf",
        target.resolve() / "y.pdf",
    ]


def test_output_dir_with_single_file(tmp_path, monkeypatch, calls):
    make_tree(tmp_path, "a.md")
    assert run(monkeypatch, tmp_path / "a.md", "--output-dir", "pdf") == 0
    assert calls == [(
        (tmp_path / "a.md").resolve(),
        tmp_path.resolve() / "pdf" / "a.pdf",
        "default",
    )]


def test_output_and_output_dir_are_mutually_exclusive(
    tmp_path, monkeypatch, calls, capsys
):
    make_tree(tmp_path, "a.md")
    code = run(
        monkeypatch, tmp_path / "a.md",
        "-o", tmp_path / "o.pdf", "--output-dir", tmp_path / "d",
    )
    assert code == 2
    assert calls == []
    assert "not allowed with" in capsys.readouterr().err


def test_output_dir_collision_rejects_whole_run(
    tmp_path, monkeypatch, calls, capsys
):
    # a/../pdf and b/../pdf both normalise to <tmp>/pdf, so x.pdf collides.
    make_tree(tmp_path, "a/x.md", "b/x.md", "b/other.md")
    code = run(
        monkeypatch, tmp_path / "*" / "*.md", "--output-dir", "../pdf"
    )
    assert code == 1
    assert calls == []
    err = capsys.readouterr().err
    assert "would both write" in err
    assert str((tmp_path / "pdf" / "x.pdf").resolve()) in err
    assert str((tmp_path / "a" / "x.md").resolve()) in err
    assert str((tmp_path / "b" / "x.md").resolve()) in err


def test_same_name_in_different_dirs_does_not_collide(
    tmp_path, monkeypatch, calls
):
    make_tree(tmp_path, "a/x.md", "b/x.md")
    assert run(monkeypatch, tmp_path / "*" / "x.md", "--output-dir", "pdf") == 0
    assert len(calls) == 2


def test_collision_checked_without_output_dir(
    tmp_path, monkeypatch, calls, capsys
):
    # a.md and a.MD both map to a.pdf next to the sources.
    make_tree(tmp_path, "a.md", "a.MD")
    if len(list(tmp_path.iterdir())) < 2:
        pytest.skip("case-insensitive filesystem")
    assert run(monkeypatch, tmp_path / "a.*") == 1
    assert calls == []
    assert "would both write" in capsys.readouterr().err


def test_oserror_in_one_file_does_not_stop_bulk(
    tmp_path, monkeypatch, capsys
):
    make_tree(tmp_path, "a.md", "b.md", "c.md")
    done = []

    def fake_convert(source, output=None, template="default"):
        if source.name == "a.md":
            raise PermissionError(13, "Permission denied")
        done.append(source.name)
        return source.with_suffix(".pdf")

    monkeypatch.setattr("md2pdf.cli.convert", fake_convert)
    assert run(monkeypatch, tmp_path / "*.md") == 1
    assert done == ["b.md", "c.md"]
    err = capsys.readouterr().err
    assert str((tmp_path / "a.md").resolve()) in err
    assert "Permission denied" in err


def test_output_dir_that_is_a_file_fails_only_that_source(
    tmp_path, monkeypatch, capsys
):
    from md2pdf import converter

    make_tree(tmp_path, "a/x.md", "b/y.md")
    (tmp_path / "a" / "pdf").write_text("i am a file")
    monkeypatch.setattr(converter.shutil, "which", lambda n: f"/usr/bin/{n}")
    ran = []
    monkeypatch.setattr(
        converter.subprocess, "run", lambda command, **kw: ran.append(command)
    )
    assert run(monkeypatch, tmp_path / "*" / "*.md", "--output-dir", "pdf") == 1
    assert len(ran) == 1 and ran[0][-1].endswith("b/pdf/y.pdf")
    assert str((tmp_path / "a" / "x.md").resolve()) in capsys.readouterr().err
