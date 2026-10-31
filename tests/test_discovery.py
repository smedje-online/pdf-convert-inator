import pytest

from md2pdf.discovery import discover


def touch(root, *names):
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# x\n")


def names(paths, root):
    return [p.relative_to(root.resolve()).as_posix() for p in paths]


def test_literal_filename(tmp_path):
    touch(tmp_path, "a.md")
    assert names(discover(["a.md"], tmp_path), tmp_path) == ["a.md"]


def test_literal_non_markdown_file_is_kept_for_converter(tmp_path):
    touch(tmp_path, "a.txt")
    assert names(discover(["a.txt"], tmp_path), tmp_path) == ["a.txt"]


def test_star_matches_only_md_in_directory(tmp_path):
    touch(tmp_path, "a.md", "b.md", "c.txt", "sub/d.md")
    assert names(discover(["*.md"], tmp_path), tmp_path) == ["a.md", "b.md"]


def test_recursive_glob(tmp_path):
    touch(tmp_path, "a.md", "sub/b.md", "sub/deep/c.md")
    result = names(discover(["**/*.md"], tmp_path), tmp_path)
    assert result == ["a.md", "sub/b.md", "sub/deep/c.md"]


def test_extension_check_is_case_insensitive(tmp_path):
    touch(tmp_path, "a.MD", "b.Md")
    assert names(discover(["*"], tmp_path), tmp_path) == ["a.MD", "b.Md"]


def test_glob_matching_is_case_sensitive(tmp_path):
    touch(tmp_path, "Readme.md", "readme.md")
    assert names(discover(["R*.md"], tmp_path), tmp_path) == ["Readme.md"]


def test_directories_and_other_files_ignored(tmp_path):
    touch(tmp_path, "a.md", "b.txt")
    (tmp_path / "dir.md").mkdir()
    assert names(discover(["*"], tmp_path), tmp_path) == ["a.md"]


def test_overlapping_patterns_deduplicated(tmp_path):
    touch(tmp_path, "a.md", "b.md")
    result = discover(["*.md", "a.md", "a*"], tmp_path)
    assert names(result, tmp_path) == ["a.md", "b.md"]


def test_result_is_sorted(tmp_path):
    touch(tmp_path, "c.md", "a.md", "b.md")
    result = discover(["c.md", "*.md"], tmp_path)
    assert names(result, tmp_path) == ["a.md", "b.md", "c.md"]


def test_no_match_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        discover(["*.md"], tmp_path)


def test_unmatched_pattern_does_not_block_others(tmp_path):
    touch(tmp_path, "a.md")
    result = discover(["nothing/*.md", "missing.md", "*.md"], tmp_path)
    assert names(result, tmp_path) == ["a.md"]


def test_all_patterns_unmatched_raises(tmp_path):
    touch(tmp_path, "a.txt")
    with pytest.raises(FileNotFoundError):
        discover(["x/*.md", "missing.md"], tmp_path)


def test_absolute_pattern(tmp_path):
    touch(tmp_path, "a.md")
    result = discover([str(tmp_path / "*.md")])
    assert names(result, tmp_path) == ["a.md"]


def test_tilde_expansion(tmp_path, monkeypatch):
    touch(tmp_path, "a.md")
    monkeypatch.setenv("HOME", str(tmp_path))
    assert names(discover(["~/*.md"]), tmp_path) == ["a.md"]
