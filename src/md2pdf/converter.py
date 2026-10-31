
import shutil
import subprocess
from importlib import resources
from pathlib import Path


def convert(
    source: Path,
    output: Path | None = None,
    template: str = "default",
) -> Path:
    """Convert a Markdown file to PDF using Pandoc."""

    source = source.expanduser().resolve()

    if not source.is_file():
        raise FileNotFoundError(
            f"Markdown file not found: {source}"
        )

    if source.suffix.lower() != ".md":
        raise ValueError(
            f"Not a Markdown file: {source}"
        )

    if output is None:
        output = source.with_suffix(".pdf")
    else:
        output = output.expanduser().resolve()

    # Templates ship inside the package. pandoc.yaml refers to header.tex
    # via ${.}, so both files must stay in the same directory on disk.
    config = (
        resources.files("md2pdf") / "templates" / template / "pandoc.yaml"
    )

    if not config.is_file():
        raise FileNotFoundError(
            f"Template not found: {config}"
        )

    if not shutil.which("pandoc"):
        raise RuntimeError(
            "Pandoc is not installed or not in PATH."
        )

    if not shutil.which("pdflatex"):
        raise RuntimeError(
            "pdfLaTeX is not installed or not in PATH."
        )

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    command = [
        "pandoc",
        str(source),
        "--defaults", str(config),
        "--resource-path", str(source.parent),
        "-o", str(output),
    ]

    subprocess.run(
        command,
        check=True
    )

    return output
