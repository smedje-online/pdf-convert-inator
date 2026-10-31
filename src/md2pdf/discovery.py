import glob
from pathlib import Path


def discover(patterns: list[str], base: Path | None = None) -> list[Path]:
    """Expand file names and glob patterns into a sorted list of Markdown files.

    Patterns without matches are skipped; an error is raised only if no
    pattern matches anything. A literal path to an existing file is kept
    as-is so the converter can report an unsupported file type.
    """

    base = (base or Path.cwd()).expanduser().resolve()
    found: set[Path] = set()

    for pattern in patterns:
        expanded = Path(pattern).expanduser()
        if not expanded.is_absolute():
            expanded = base / expanded
        text = str(expanded)

        if not glob.has_magic(text):
            if expanded.is_file():
                found.add(expanded.resolve())
            continue

        for match in glob.glob(text, recursive=True):
            path = Path(match)
            if path.is_file() and path.suffix.lower() == ".md":
                found.add(path.resolve())

    if not found:
        raise FileNotFoundError(
            "No files match: " + ", ".join(patterns)
        )

    return sorted(found)
