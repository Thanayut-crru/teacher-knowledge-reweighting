"""Make template/data-template.docx from the MDPI MAKE template already converted to .docx.

usage: python -I make_data_template.py

MDPI's site refuses automated downloads, so the Data template (data-template.dot) could not be fetched.
All MDPI journal templates share the same styles, page layout, first-page box, and back matter; they differ
only in the journal name, volume, and logo. This script copies the MAKE template, writes "Data" and
volume 11 (2026) in the running header and first-page footer, and replaces the MAKE logo on the first page
with the journal name in text. If the official data-template.dot is downloaded later, convert it to .docx in
Word and pass it to build_mdpi.py with --template instead.
"""
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = Path(r"D:\ผอ\make_edit(1)\build\template\make-template.docx")
TARGET = HERE / "template" / "data-template.docx"

NAME_RUN = ('<w:r><w:rPr><w:rFonts w:ascii="Palatino Linotype" w:hAnsi="Palatino Linotype"/><w:b/><w:i/>'
            '<w:color w:val="1F3864"/><w:sz w:val="40"/></w:rPr><w:t>Data</w:t></w:r>')


def edit(name, xml):
    if name in ("word/header1.xml", "word/footer2.xml"):
        xml = xml.replace(">Mach. Learn. Knowl. Extr. <", ">Data <")
        xml = re.sub(r">\s8(,?)<", r"> 11\1<", xml)            # volume 8 (MAKE 2026) -> 11 (Data 2026)
    if name == "word/header3.xml":                             # first-page header: journal logo, then MDPI logo
        logo = re.search(r'<w:r>(?:(?!</w:r>).)*?r:embed="rId1"(?:(?!</w:r>).)*?</w:r>', xml, re.S)
        if not logo:
            raise SystemExit("journal logo not found in header3.xml")
        xml = xml[:logo.start()] + NAME_RUN + xml[logo.end():]
    if name == "word/_rels/header3.xml.rels":
        xml = re.sub(r'<Relationship Id="rId1"[^>]*/>', "", xml)
    return xml


def main():
    TARGET.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(SOURCE) as zin, zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.endswith("/") or item.filename == "word/media/image1.png":   # MAKE logo
                continue
            data = zin.read(item.filename)
            if item.filename.endswith((".xml", ".rels")):
                data = edit(item.filename, data.decode("utf-8")).encode("utf-8")
            zout.writestr(item, data)
    with zipfile.ZipFile(TARGET) as z:
        left = [n for n in z.namelist() if n.endswith((".xml", ".rels"))
                and re.search(r"Mach\. Learn|Knowl\. Extr|image1\.png", z.read(n).decode("utf-8"))]
    if left:
        raise SystemExit(f"MAKE references left in: {left}")
    print(f"wrote {TARGET}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
