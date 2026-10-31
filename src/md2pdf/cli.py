
import argparse
import subprocess
import sys
from pathlib import Path

from md2pdf.converter import convert, output_path
from md2pdf.discovery import discover


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown files to PDF."
    )

    parser.add_argument(
        "input",
        nargs="+",
        help="Markdown file(s) or glob pattern(s) to convert"
    )

    destination = parser.add_mutually_exclusive_group()

    destination.add_argument(
        "-o", "--output",
        type=Path,
        help="Output PDF path (single input file only; relative to the "
             "current directory)"
    )

    destination.add_argument(
        "--output-dir",
        type=Path,
        metavar="DIR",
        help="Directory for the PDF files. A relative path is resolved "
             "against each source file's directory; missing directories "
             "are created"
    )

    parser.add_argument(
        "-t", "--template",
        default="default",
        help="Document template (default: default)"
    )

    args = parser.parse_args()

    try:
        sources = discover(args.input)
    except FileNotFoundError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    if args.output is not None and len(sources) > 1:
        print(
            "Error: -o/--output can only be used with a single input file.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Reject the whole run before any conversion if outputs would collide.
    planned: dict[Path, Path] = {}

    for source in sources:
        target = output_path(source, args.output, args.output_dir)
        if target in planned:
            print(
                f"Error: {planned[target]} and {source} would both "
                f"write {target}",
                file=sys.stderr,
            )
            sys.exit(1)
        planned[target] = source

    failed = False

    for source in sources:
        output = args.output

        if args.output_dir is not None:
            output = output_path(source, output_dir=args.output_dir)

        try:
            output = convert(
                source=source,
                output=output,
                template=args.template,
            )
            print(f"PDF created: {output}")

        except (
            OSError,
            ValueError,
            RuntimeError,
            subprocess.CalledProcessError,
        ) as error:
            print(f"Error: {source}: {error}", file=sys.stderr)
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
