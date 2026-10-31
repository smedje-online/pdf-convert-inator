
import argparse
import subprocess
import sys
from pathlib import Path

from md2pdf.converter import convert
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

    parser.add_argument(
        "-o", "--output",
        type=Path,
        help="Output PDF path"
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

    failed = False

    for source in sources:
        try:
            output = convert(
                source=source,
                output=args.output,
                template=args.template,
            )
            print(f"PDF created: {output}")

        except (
            FileNotFoundError,
            ValueError,
            RuntimeError,
            subprocess.CalledProcessError,
        ) as error:
            print(f"Error: {error}", file=sys.stderr)
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
