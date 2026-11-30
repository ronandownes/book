#!/usr/bin/env python3
"""Build the PDF edition from PreTeXt's LaTeX output and prepared assets."""

from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LATEX_DIR = ROOT / "output" / "print-latex"
LATEX_SOURCE = LATEX_DIR / "main.tex"
LATEX_PDF = LATEX_DIR / "main.pdf"
PRINT_PDF = ROOT / "output" / "print" / "well-connected-maths.pdf"
SVG_GRAPHIC = re.compile(r"(external/[^{}\s]+)\.svg(?=})", re.IGNORECASE)


def use_prepared_pdf_graphics() -> int:
    source = LATEX_SOURCE.read_text(encoding="utf-8")

    def pdf_graphic(match: re.Match[str]) -> str:
        relative_pdf = Path(match.group(1) + ".pdf")
        pdf_path = LATEX_DIR / relative_pdf
        if not pdf_path.is_file():
            raise SystemExit(
                "PreTeXt requested an SVG for print, but its prepared PDF is missing: "
                + relative_pdf.as_posix()
            )
        return relative_pdf.as_posix()

    updated, count = SVG_GRAPHIC.subn(pdf_graphic, source)
    if count == 0:
        pdf_graphics = set(
            re.findall(r"(external/[^{}\\s]+)\\.pdf(?=})", source, re.IGNORECASE)
        )
        if not pdf_graphics:
            raise SystemExit(
                "PreTeXt generated neither SVG references nor explicit prepared PDF graphics."
            )
        missing = sorted(
            graphic + ".pdf"
            for graphic in pdf_graphics
            if not (LATEX_DIR / (graphic + ".pdf")).is_file()
        )
        if missing:
            raise SystemExit("Prepared print graphics are missing: " + ", ".join(missing))
        print(f"PreTeXt selected {len(pdf_graphics)} prepared PDF graphics directly.")
        return 0
    LATEX_SOURCE.write_text(updated, encoding="utf-8")
    print(f"Using prepared PDF versions of {count} SVG graphics in the print edition.")
    return count


def main() -> None:
    subprocess.run(["pretext", "build", "print-latex"], cwd=ROOT, check=True)
    if not LATEX_SOURCE.is_file():
        raise SystemExit(f"PreTeXt did not create {LATEX_SOURCE.relative_to(ROOT)}")

    external = LATEX_DIR / "external"
    shutil.copytree(ROOT / "assets", external, dirs_exist_ok=True)
    use_prepared_pdf_graphics()
    subprocess.run(
        [
            "latexmk",
            "-xelatex",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            "main.tex",
        ],
        cwd=LATEX_DIR,
        check=True,
    )
    if not LATEX_PDF.is_file() or LATEX_PDF.stat().st_size < 50_000:
        raise SystemExit("The compiled PDF is missing or unexpectedly small.")

    PRINT_PDF.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(LATEX_PDF, PRINT_PDF)
    print(f"Built print edition: {PRINT_PDF.relative_to(ROOT)} ({PRINT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
