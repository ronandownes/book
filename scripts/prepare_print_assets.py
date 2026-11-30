#!/usr/bin/env python3
"""Prepare the Well Connected Maths cover and SVG artwork for PDF output."""

from pathlib import Path

import pymupdf
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source" / "main.ptx"
ASSETS = ROOT / "assets"
COVER = ASSETS / "well-connected-maths-cover.webp"
COVER_PDF = ASSETS / "well-connected-maths-cover.pdf"


def main() -> None:
    document = etree.parse(str(SOURCE))
    document.xinclude()
    svg_sources = sorted(
        {
            image.get("source")
            for image in document.xpath(".//image[@source]")
            if image.get("source").lower().endswith(".svg")
        }
    )
    if not svg_sources:
        raise SystemExit("No SVG image sources were found in the book.")

    for source in svg_sources:
        svg_path = (ASSETS / source).resolve()
        if ASSETS.resolve() not in svg_path.parents:
            raise SystemExit(f"Image path leaves the assets directory: {source}")
        if not svg_path.is_file():
            raise SystemExit(f"SVG image is missing: {svg_path.relative_to(ROOT)}")

        pdf_path = svg_path.with_suffix(".pdf")
        svg_document = pymupdf.open(str(svg_path))
        try:
            pdf_bytes = svg_document.convert_to_pdf()
        finally:
            svg_document.close()
        if not pdf_bytes.startswith(b"%PDF-"):
            raise SystemExit(f"Could not convert SVG to PDF: {source}")
        pdf_path.write_bytes(pdf_bytes)

    if not COVER.is_file():
        raise SystemExit(f"Cover image is missing: {COVER.relative_to(ROOT)}")
    with Image.open(COVER) as image:
        image.convert("RGB").save(COVER_PDF, "PDF", resolution=300.0)
    if COVER_PDF.stat().st_size < 10_000:
        raise SystemExit("The prepared PDF cover is unexpectedly small.")

    print(f"Prepared {len(svg_sources)} vector diagrams for the PDF edition.")
    print(f"Prepared front cover: {COVER_PDF.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
