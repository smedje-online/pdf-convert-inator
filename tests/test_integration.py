import shutil

import pytest

from md2pdf.converter import convert

pytestmark = pytest.mark.skipif(
    not (shutil.which("pandoc") and shutil.which("pdflatex")),
    reason="pandoc and pdflatex are required",
)


def test_real_pdf_with_packaged_template(tmp_path):
    source = tmp_path / "doc.md"
    source.write_text("# Overskrift\n\nÆøå – en lille test.\n\n- punkt\n")

    output = convert(source)

    assert output == source.resolve().with_suffix(".pdf")
    assert output.read_bytes().startswith(b"%PDF")
