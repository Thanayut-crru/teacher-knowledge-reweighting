"""Render manuscript_data.docx to PDF with Word, then put the original figure files back into the PDF.

usage: python -I make_pdf.py [output.pdf] [input.docx]

Word's PDF export downsamples pictures to about 200 ppi whatever the document's image settings
(doNotAutoCompressPictures is set, and w14:defaultImageDpi of 0, 330, 600, and 32767 made no difference;
tested 30 Nov 2026). This script exports with word_pdf.vbs, then replaces each figure image in the PDF by
the PNG file that build_mdpi.py inserted into the document (600 dpi since 27 Nov 2026), at the same
position and size, so that the PDF shows the figures at full resolution. The journal logo on page 1 is
left as Word wrote it. The figures are matched to the @FIGn lines of manuscript_data.md in order, and
each match is checked by aspect ratio.
"""
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pymupdf
from PIL import Image

HERE = Path(__file__).resolve().parent
DOCX = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent / "manuscript_data.docx"
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent / "manuscript_data.pdf"
MIN_FIGURE_WIDTH = 500  # pixels in Word's PDF; the logo is 156 pixels wide

spec = importlib.util.spec_from_file_location("build_mdpi", HERE / "build_mdpi.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    order = re.findall(r"^@(FIG\d+)\s*$", (HERE / "manuscript_data.md").read_text(encoding="utf-8"), re.M)
    pngs = [Path(B.FIGS[k][0]) for k in order]
    word_pdf = OUT.with_name(OUT.stem + "_word.pdf")
    subprocess.run(["cscript", "//nologo", str(HERE / "word_pdf.vbs"), str(DOCX), str(word_pdf)], check=True)
    doc = pymupdf.open(word_pdf)
    found = [(page, img[0], img[2], img[3]) for page in doc for img in page.get_images(full=True)
             if img[2] >= MIN_FIGURE_WIDTH]
    if len(found) != len(pngs):
        raise SystemExit(f"{len(found)} figure images in the PDF, {len(pngs)} @FIG lines in the manuscript")
    for (page, xref, w, h), png in zip(found, pngs):
        width, height = Image.open(png).size
        if abs(width / height - w / h) > 0.01 * w / h:
            raise SystemExit(f"page {page.number + 1}: image {w}x{h} does not match {png.name} ({width}x{height})")
        page.replace_image(xref, filename=str(png))
        print(f"page {page.number + 1}: {w}x{h} replaced by {png.name} ({width}x{height})")
    doc.save(OUT, garbage=3, deflate=True)
    doc.close()
    word_pdf.unlink()
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
