# md2pdf

**Markdown to PDF.** A simple Python CLI with batch conversion, glob patterns, and flexible output paths.

md2pdf uses [Pandoc](https://pandoc.org/) and LaTeX to turn Markdown files into PDFs. It supports single files, multiple files and recursive glob patterns, with a bundled default document template.

## Requirements

- Python 3.10 or newer
- Pandoc
- A LaTeX installation providing `pdflatex`

Pandoc and LaTeX are external programs; installing the Python package does not install them.

On Linux Mint / Ubuntu, for example:

```bash
sudo apt install pandoc texlive-latex-base texlive-latex-recommended
```

Depending on the template and Markdown content, additional LaTeX packages may be needed.

## Install

For everyday CLI use, install with [pipx](https://pipx.pypa.io/):

```bash
sudo apt install pipx
pipx ensurepath
# Run from the cloned repository directory:
pipx install .
```

Open a new terminal if necessary, then check:

```bash
md2pdf --help
```

For development, use a virtual environment in the repository:

```bash
python -m pip install -e .
```

To deploy later source changes to a pipx installation, reinstall or upgrade the installed package; editable development changes are not automatically reflected in the pipx copy.

## Usage

Convert one file, writing the PDF alongside the Markdown source:

```bash
md2pdf notes.md
```

Specify an output **file** (relative paths are resolved from the current working directory):

```bash
md2pdf notes.md -o exports/notes.pdf
```

Convert several files or use glob patterns:

```bash
md2pdf intro.md handout.md
md2pdf '10-handout-blok-*.md'
md2pdf '**/*-handout-*.md'
```

Quotes preserve the glob pattern for md2pdf to expand, rather than the shell.

Write PDFs into a directory relative to **each source file**:

```bash
md2pdf '**/*.md' --output-dir pdf
```

For example, `session-10/handout.md` becomes `session-10/pdf/handout.pdf`. Missing output directories are created automatically.

Use an absolute output directory to collect PDFs in one place:

```bash
md2pdf '**/*-handout-*.md' --output-dir /tmp/handouts
```

**Important:** `-o` and `--output-dir` cannot be used together, and `-o` accepts only one matched source file.

### Templates

The default Pandoc configuration and its LaTeX header are packaged with md2pdf. Choose an installed, named template with:

```bash
md2pdf notes.md --template default
```

The current distribution includes the `default` template. Arbitrary template paths are not supported by `--template`.

### Errors and output collisions

- A conversion failure for one input does not stop the remaining files; the command exits with status `1` if any conversion failed.
- If two source files in the same invocation would write to the same PDF path, md2pdf rejects the whole batch before converting anything.
- Existing PDFs at destination paths may be overwritten.
- Glob matching follows the platform's case sensitivity; `.md` extension checking is case-insensitive. Patterns with no matches are ignored if another pattern matches files; if none match, the command fails.

## VSCodium integration

md2pdf can be called from VSCodium **Tasks** without an extension. Open **Tasks: Open User Tasks** in the Command Palette and add tasks like these:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "md2pdf: Active file",
      "type": "process",
      "command": "${userHome}/.local/bin/md2pdf",
      "args": ["${file}", "--output-dir", "pdf"],
      "problemMatcher": []
    },
    {
      "label": "md2pdf: Bulk",
      "type": "process",
      "command": "${userHome}/.local/bin/md2pdf",
      "args": ["${workspaceFolder}/**/${input:pattern}", "--output-dir", "pdf"],
      "problemMatcher": []
    }
  ],
  "inputs": [
    {
      "id": "pattern",
      "type": "promptString",
      "description": "Markdown filename pattern",
      "default": "*-handout-*.md"
    }
  ]
}
```

Run a task using **Tasks: Run Task**. The example assumes pipx exposes the executable at `~/.local/bin/md2pdf`; adjust `command` if installed elsewhere.

> Marp presentations should be exported with Marp itself if you want slide-shaped PDFs. md2pdf creates ordinary LaTeX-based documents.

## Development and tests

The code is organized into three modules:

- `discovery.py` — find input files from file names and glob patterns.
- `converter.py` — resolve PDF paths and call Pandoc.
- `cli.py` — parse arguments, detect output collisions and coordinate conversions.

Run the tests from a development environment with pytest installed:

```bash
python -m pip install pytest
python -m pytest
```

Some tests invoke Pandoc and LaTeX and are skipped when these programs are unavailable.

## License

No license is specified here. Add a `LICENSE` file if you intend to define terms for reuse and redistribution.
