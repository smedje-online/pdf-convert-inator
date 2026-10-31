import subprocess
from importlib import resources

import pytest

from md2pdf import converter


@pytest.fixture
def run_calls(monkeypatch):
    """Pretend pandoc and pdflatex exist, and record subprocess.run calls."""
    recorded = []
    monkeypatch.setattr(
        converter.shutil, "which", lambda name: f"/usr/bin/{name}"
    )

    def fake_run(command, **kwargs):
        recorded.append((command, kwargs))

    monkeypatch.setattr(converter.subprocess, "run", fake_run)
    return recorded


@pytest.fixture
def md(tmp_path):
    path = tmp_path / "doc.md"
    path.write_text("# x\n")
    return path


def test_packaged_template_files_sit_together():
    base = resources.files("md2pdf") / "templates" / "default"
    assert (base / "pandoc.yaml").is_file()
    # pandoc.yaml refers to header.tex through ${.}
    assert (base / "header.tex").is_file()
    assert "${.}/header.tex" in (base / "pandoc.yaml").read_text()


def test_missing_source_raises(tmp_path, run_calls):
    with pytest.raises(FileNotFoundError, match="Markdown file not found"):
        converter.convert(tmp_path / "nope.md")
    assert run_calls == []


def test_directory_as_source_raises(tmp_path, run_calls):
    (tmp_path / "dir.md").mkdir()
    with pytest.raises(FileNotFoundError):
        converter.convert(tmp_path / "dir.md")


def test_non_markdown_suffix_raises(tmp_path, run_calls):
    path = tmp_path / "a.txt"
    path.write_text("x")
    with pytest.raises(ValueError, match="Not a Markdown file"):
        converter.convert(path)
    assert run_calls == []


def test_uppercase_suffix_accepted(tmp_path, run_calls):
    path = tmp_path / "A.MD"
    path.write_text("x")
    assert converter.convert(path) == path.resolve().with_suffix(".pdf")


def test_default_output_next_to_source(md, run_calls):
    assert converter.convert(md) == md.resolve().with_suffix(".pdf")


def test_explicit_output_creates_parent_directories(tmp_path, md, run_calls):
    out = tmp_path / "new" / "deeper" / "out.pdf"
    assert converter.convert(md, out) == out.resolve()
    assert out.parent.is_dir()


def test_output_tilde_is_expanded(tmp_path, md, run_calls, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    result = converter.convert(md, converter.Path("~/out.pdf"))
    assert result == (tmp_path / "out.pdf").resolve()


def test_unknown_template_raises(md, run_calls):
    with pytest.raises(FileNotFoundError, match="Template not found"):
        converter.convert(md, template="does-not-exist")
    assert run_calls == []


def test_missing_pandoc_raises(md, run_calls, monkeypatch):
    monkeypatch.setattr(
        converter.shutil, "which",
        lambda name: None if name == "pandoc" else f"/usr/bin/{name}",
    )
    with pytest.raises(RuntimeError, match="Pandoc"):
        converter.convert(md)
    assert run_calls == []


def test_missing_pdflatex_raises(md, run_calls, monkeypatch):
    monkeypatch.setattr(
        converter.shutil, "which",
        lambda name: None if name == "pdflatex" else f"/usr/bin/{name}",
    )
    with pytest.raises(RuntimeError, match="pdfLaTeX"):
        converter.convert(md)
    assert run_calls == []


def test_pandoc_command_line(tmp_path, md, run_calls):
    out = tmp_path / "out.pdf"
    converter.convert(md, out)

    expected_config = (
        resources.files("md2pdf") / "templates" / "default" / "pandoc.yaml"
    )
    assert run_calls == [(
        [
            "pandoc",
            str(md.resolve()),
            "--defaults", str(expected_config),
            "--resource-path", str(md.resolve().parent),
            "-o", str(out.resolve()),
        ],
        {"check": True},
    )]


def test_pandoc_failure_propagates(md, run_calls, monkeypatch):
    def failing_run(command, **kwargs):
        raise subprocess.CalledProcessError(43, command)

    monkeypatch.setattr(converter.subprocess, "run", failing_run)
    with pytest.raises(subprocess.CalledProcessError):
        converter.convert(md)


def test_output_path_default_next_to_source(tmp_path):
    src = tmp_path / "a.b.md"
    assert converter.output_path(src) == tmp_path.resolve() / "a.b.pdf"


def test_output_path_explicit_output_wins(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    result = converter.output_path(
        tmp_path / "a.md", converter.Path("~/o.pdf")
    )
    assert result == (tmp_path / "o.pdf").resolve()


def test_output_path_relative_dir_follows_source_not_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    src = tmp_path / "sub" / "A.MD"
    result = converter.output_path(src, output_dir=converter.Path("pdf"))
    assert result == tmp_path.resolve() / "sub" / "pdf" / "A.pdf"


def test_output_path_absolute_dir_used_directly(tmp_path):
    target = tmp_path / "out"
    result = converter.output_path(
        tmp_path / "sub" / "a.md", output_dir=target
    )
    assert result == target.resolve() / "a.pdf"


def test_output_path_dir_is_normalised(tmp_path, monkeypatch):
    src = tmp_path / "a" / "x.md"
    result = converter.output_path(src, output_dir=converter.Path("../pdf"))
    assert result == tmp_path.resolve() / "pdf" / "x.pdf"
    monkeypatch.setenv("HOME", str(tmp_path))
    result = converter.output_path(src, output_dir=converter.Path("~/o"))
    assert result == tmp_path.resolve() / "o" / "x.pdf"


def test_output_path_does_not_touch_disk(tmp_path):
    converter.output_path(tmp_path / "a.md", output_dir=converter.Path("new"))
    assert list(tmp_path.iterdir()) == []
