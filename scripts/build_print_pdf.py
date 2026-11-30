#!/usr/bin/env python3
"""Build the PDF edition from PreTeXt's LaTeX output and prepared assets."""

from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LATEX_DIR = ROOT / "output" / "print-latex"
LATEX_SOURCE = LATEX_DIR / "main.tex"
LATEX_PDF = LATEX_DIR / "main.pdf"
PRINT_PDF = ROOT / "output" / "print" / "well-connected-maths.pdf"


def main() -> None:
    subprocess.run(["pretext", "build", "print-latex"], cwd=ROOT, check=True)
    if not LATEX_SOURCE.is_file():
        raise SystemExit(f"PreTeXt did not create {LATEX_SOURCE.relative_to(ROOT)}")

    external = LATEX_DIR / "external"
    shutil.copytree(ROOT / "assets", external, dirs_exist_ok=True)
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
