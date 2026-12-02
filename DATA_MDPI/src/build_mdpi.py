"""Build the submission to Data (MDPI) from manuscript_data.md and cover_letter_data.md.

usage: python -I build_mdpi.py [--template path/to/data-template.docx]

Writes ../manuscript_data.docx in the MDPI template (template/data-template.docx, made by
make_data_template.py) and ../cover_letter_data.docx. Numbers come from ../../manuscript/src/values.py and
the tables and figure captions from ../../manuscript/src/build_docx.py, the builder of the CAEAI version,
so both versions report the same results; importing that builder writes nothing.

Markup in the .md files: "# ", "## ", "### " headings; blank-line separated paragraphs; [[missing
information]] in yellow; {{detail to confirm}} in turquoise; <<key>> a value from values.py; [@key] or
[@key1; @key2] a citation, numbered in order of first appearance (text, tables, and captions) as MDPI
requires; **bold**; *italic*; _{subscript}; ^{superscript}. Front matter: @TITLE, @AUTHORS, @AFFIL mark | text,
@CORRESP, @ABSTRACT, @KEYWORDS. Body: @TABLEn and @FIGn; @BACK "Label: text" for the back matter; an
@ABBREV block with one "abbreviation<TAB>definition" per line; @REF key | reference under # References.
Prints the abstract length (MDPI: about 200 words at most), the yellow and turquoise marks left, unused or
missing references, and every claim in values.CLAIMS that no longer holds.
"""
import argparse
import copy
import importlib.util
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt
from docx.text.paragraph import Paragraph
from PIL import ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
SRC = HERE / "manuscript_data.md"
LETTER = HERE / "cover_letter_data.md"
TEMPLATE = HERE / "template" / "data-template.docx"
CAEAI = HERE.parents[1] / "manuscript" / "src" / "build_docx.py"

spec = importlib.util.spec_from_file_location("caeai_build", CAEAI)
CA = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CA)
RES = CA.RES

TOKEN = re.compile(r"(\[\[.*?\]\]|\{\{.*?\}\}|<<[^<>]+>>|\[@[^\]]+\]|\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]*\}|\^\{[^}]*\})")
MARKS = {"yellow": 0, "turquoise": 0}
COLUMN, FULL, TEXT_INDENT = 7857, 10465, 2608      # text column, full width, and text indent, in twips
FONTS = {False: ImageFont.truetype(r"C:\Windows\Fonts\pala.ttf", 1000),
         True: ImageFont.truetype(r"C:\Windows\Fonts\palab.ttf", 1000)}
GAP = 140                                           # space between table columns, in twips
FULL_WIDTH_FIGURES = {"FIG2", "FIG3", "FIG4"}       # two- and multi-panel figures
ABSTRACT_MAX = 200

# tables and captions of the CAEAI version, with the changes for this version
TABLES = copy.deepcopy(CA.TABLES)
FIGS = {k: (path, caption) for k, (path, caption) in CA.FIGS.items()}
PROSE_SHARES = {"TABLE2": (0.20, 0.42, 0.38), "TABLE3": (0.09, 0.40, 0.17, 0.34)}


def fix_text(s):
    # code 6 of X17, recorded by the schools as จีนฮ่อ: "Chin Haw" in draft 6 (authors, 25 Nov 2026), Yunnanese
    # Chinese in this version (authors, 30 Nov 2026), with the recorded term given once in Table 2
    s = s.replace("Akha, Lahu, Chinese Haw, Tai Yai, other", "Akha, Lahu, Yunnanese Chinese (recorded as Chin Haw), "
                  "Tai Yai (Shan), other")
    s = s.replace("Chinese Haw", "Yunnanese Chinese")
    return s.replace("(Nadeau & Bengio, 2003)", "[@nadeau2003]")


for spec_ in TABLES.values():
    for field in ("caption", "note"):
        spec_[field] = fix_text(spec_[field])
    spec_["header"] = [fix_text(h) for h in spec_["header"]]
    spec_["rows"] = [[fix_text(c) for c in row] for row in spec_["rows"]]
FIGS = {k: (p, fix_text(c)) for k, (p, c) in FIGS.items()}
# Table 1: name each section once, on its first row
TABLES["TABLE1"]["rows"] = [[("" if i and row[0] == TABLES["TABLE1"]["rows"][i - 1][0] else row[0]), *row[1:]]
                            for i, row in enumerate(TABLES["TABLE1"]["rows"])]
# amendment 4 (27 Nov 2026): Table 8 is the unit-level outcomes, so the agreement table becomes Table 9; in
# Appendix A, Table A1 is the column multipliers of M5 (cited first, in Section 3.5) and Table A2 the two kinds
# of interval
TABLES["TABLE9"] = TABLES.pop("TABLE8")
TABLES["TABLE8"] = TABLES.pop("TABLE_UNITS")
TABLES["TABLEA2"] = TABLES.pop("TABLEA1")
TABLES["TABLEA1"] = TABLES.pop("TABLE_COLW")
TABLES["TABLE6"]["note"] = TABLES["TABLE6"]["note"].replace("Table A1", "Table A2")
TABLES["TABLE2"]["note"] += (" Ethnicity and language is the name used in the survey; its language part is represented "
                             "only by after-school Chinese lessons, because the students' home language was not recorded.")


class Citations:
    def __init__(self, refs):
        self.refs, self.order = refs, []

    def number(self, key):
        if key not in self.refs:
            raise SystemExit(f"no reference for [@{key}]")
        if key not in self.order:
            self.order.append(key)
        return self.order.index(key) + 1

    def label(self, keys):
        nums = sorted({self.number(k) for k in keys})
        parts, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            parts.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ",".join(map(str, nums[i:j + 1])))
            i = j + 1
        return "[" + ",".join(parts) + "]"


CITE = None


def inline(p, text, mark=None, bold=False, italic=False, size=None):
    """Add `text` to paragraph p as runs, resolving the markup."""
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("[[") and part.endswith("]]"):
            MARKS["yellow"] += 1
            inline(p, part[2:-2], WD_COLOR_INDEX.YELLOW, bold, italic, size)
            continue
        if part.startswith("{{") and part.endswith("}}"):
            MARKS["turquoise"] += 1
            inline(p, part[2:-2], WD_COLOR_INDEX.TURQUOISE, bold, italic, size)
            continue
        if part.startswith("<<") and part.endswith(">>"):
            key = part[2:-2]
            if key not in RES.V:
                raise SystemExit(f"no value for <<{key}>>")
            inline(p, RES.V[key], mark, bold, italic, size)
            continue
        if part.startswith("[@"):
            part = CITE.label(re.findall(r"@([\w-]+)", part))
        run_bold, run_italic = bold, italic
        sub = sup = False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, run_bold = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, run_italic = part[1:-1], True
        elif part.startswith("_{") and part.endswith("}"):
            part, sub = part[2:-1], True
        elif part.startswith("^{") and part.endswith("}"):
            part, sup = part[2:-1], True
        run = p.add_run(part)
        run.bold = run_bold or None
        run.italic = run_italic or None
        run.font.subscript = sub or None
        run.font.superscript = sup or None
        if mark:
            run.font.highlight_color = mark
        if size:
            run.font.size = Pt(size)


def plain(text):
    """Text as it will read, for counting words and measuring table cells."""
    text = re.sub(r"<<([^<>]+)>>", lambda m: RES.V[m.group(1)], text)
    text = re.sub(r"\[@[^\]]+\]", "[1]", text)
    return re.sub(r"\[\[|\]\]|\{\{|\}\}|\*|_\{|\^\{|\}", "", text)


def text_width(text, bold, size):
    return FONTS[bold].getlength(text) / 1000 * size * 20


def column_widths(rows, width, size):
    """Each column at least as wide as its longest word; the rest of the width is shared by how much
    wider each column's longest body cell is (from the MAKE builder, build_docx_mdpi.py)."""
    cells = [[plain(c) for c in row] for row in rows]
    n = len(cells[0])
    minimum = [max(max((text_width(w, r == 0, size) for w in re.split(r"[ \t]+", row[c]) if w), default=0)
                   for r, row in enumerate(cells)) + GAP for c in range(n)]
    desired = [max(max((text_width(row[c], False, size) for row in cells[1:]), default=0) + GAP, m)
               for c, m in zip(range(n), minimum)]
    if sum(minimum) >= width:
        return [int(width * m / sum(minimum)) for m in minimum]
    if sum(desired) <= width:
        return [int(d + (width - sum(desired)) * d / sum(desired)) for d in desired]
    wrap = set()
    while True:
        rest = width - sum(desired[c] for c in range(n) if c not in wrap)
        if wrap and rest >= sum(minimum[c] for c in wrap):
            break
        wrap.add(max((c for c in range(n) if c not in wrap), key=lambda c: desired[c]))
    slack = {c: desired[c] - minimum[c] for c in wrap}
    extra = rest - sum(minimum[c] for c in wrap)
    return [int(minimum[c] + extra * slack[c] / max(sum(slack.values()), 1)) if c in wrap else int(desired[c])
            for c in range(n)]


class Builder:
    def __init__(self, template):
        self.doc = Document(template)
        for name in ("MDPI_2.1_heading1", "MDPI_2.2_heading2", "MDPI_2.3_heading3"):
            ppr = self.doc.styles[name].element.find(qn("w:pPr"))
            level = ppr.find(qn("w:outlineLvl")) if ppr is not None else None
            if level is not None:
                ppr.remove(level)
        self.body = self.doc.element.body
        tables = self.doc.tables
        self.data_table = copy.deepcopy(tables[1]._tbl)
        self.abbreviation_table = copy.deepcopy(tables[6]._tbl)
        paragraphs = self.doc.paragraphs
        end = next(i for i, p in enumerate(paragraphs) if p.style.name == "MDPI_1.9_line")
        self.front = paragraphs[:end + 1]
        self.notes = [p for p in paragraphs if p.style.name == "MDPI_6.3_notes"][-1]._p
        start = paragraphs[end + 1]._p
        removing = False
        for child in list(self.body.iterchildren()):
            if child is start:
                removing = True
            if child.tag == qn("w:sectPr"):
                break
            if removing:
                self.body.remove(child)
        self.sect = self.body.find(qn("w:sectPr"))
        self.abstract_words = 0

    def paragraph(self, style, text=None, **kw):
        p = self.doc.add_paragraph(style=style)
        if text is not None:
            inline(p, text, **kw)
        return p

    @staticmethod
    def clear(p_el):
        for child in list(p_el):
            if child.tag != qn("w:pPr"):
                p_el.remove(child)

    # ---- front matter ------------------------------------------------------------------------
    def front_matter(self, meta):
        article_type, title_p, authors, aff1, aff2, corresponding, _, abstract_p, keywords_p = self.front[:9]
        for p in (article_type, title_p, authors, corresponding, abstract_p):
            self.clear(p._p)
        article_type.add_run("Article")
        inline(title_p, meta["title"])
        inline(authors, meta["authors"])
        lines = [aff1._p, aff2._p]
        while len(lines) < len(meta["affiliations"]):
            extra = copy.deepcopy(lines[-1])
            lines[-1].addnext(extra)
            lines.append(extra)
        for p_el in lines[len(meta["affiliations"]):]:
            p_el.getparent().remove(p_el)
        for p_el, (mark, text) in zip(lines, meta["affiliations"]):
            p = Paragraph(p_el, self.doc._body)
            self.clear(p_el)
            p.add_run(mark).font.superscript = True
            p.add_run("\t")
            inline(p, text)
        corresponding.add_run("*").bold = True
        corresponding.add_run("\t")
        inline(corresponding, meta["correspondence"])
        inline(abstract_p, meta["abstract"])
        self.abstract_words = len(plain(meta["abstract"]).split())
        for run in keywords_p.runs[1:]:
            run._r.getparent().remove(run._r)
        keywords_p.add_run(meta["keywords"])
        props = self.doc.core_properties
        now = datetime.now(timezone.utc).replace(microsecond=0)
        props.title, props.keywords = plain(meta["title"]), meta["keywords"]
        props.author = props.last_modified_by = props.subject = props.comments = props.category = ""
        props.created = props.modified = now
        props.revision = 1

    # ---- body blocks -------------------------------------------------------------------------
    def table(self, key):
        spec_ = TABLES[key]
        label = key[5:]
        cap = self.paragraph("MDPI_4.1_table_caption")
        cap.add_run(f"Table {label}. ").bold = True
        inline(cap, spec_["caption"])
        cap.paragraph_format.keep_with_next = True
        rows = [spec_["header"]] + spec_["rows"]
        n = len(rows[0])
        size = 10 if n <= 6 else 9
        shares = PROSE_SHARES.get(key)
        width = FULL if (n >= 5 or shares) else COLUMN
        widths = [int(width * s) for s in shares] if shares else column_widths(rows, width, size)
        cells = [[plain(c) for c in row] for row in rows[1:]]
        left = [bool(shares) or c == 0 and key != "TABLE1"
                or any(text_width(row[c], False, size) + GAP > widths[c] + 1 for row in cells) for c in range(n)]
        if key == "TABLE1":
            left = [True, True, False]
        tbl = copy.deepcopy(self.data_table)
        tblPr = tbl.find(qn("w:tblPr"))
        tblPr.find(qn("w:tblW")).set(qn("w:w"), str(width))
        tblPr.find(qn("w:tblInd")).set(qn("w:w"), str(0 if width == FULL else TEXT_INDENT))
        margins = tblPr.find(qn("w:tblCellMar"))
        if margins is None:
            margins = OxmlElement("w:tblCellMar")
            tblPr.append(margins)
        for side in ("w:left", "w:right"):
            m = margins.find(qn(side))
            if m is None:
                m = OxmlElement(side)
                margins.append(m)
            m.set(qn("w:w"), str(GAP // 2))
            m.set(qn("w:type"), "dxa")
        prototypes = tbl.findall(qn("w:tr"))
        header_row, body_row = prototypes[0], prototypes[-1]
        for tr in prototypes:
            tbl.remove(tr)
        grid = tbl.find(qn("w:tblGrid"))
        for col in list(grid):
            grid.remove(col)
        for w in widths:
            col = OxmlElement("w:gridCol")
            col.set(qn("w:w"), str(w))
            grid.append(col)
        for r, values in enumerate(rows):
            tr = copy.deepcopy(header_row if r == 0 else body_row)
            tcs = tr.findall(qn("w:tc"))
            for tc in tcs[1:]:
                tr.remove(tc)
            first = tcs[0]
            tr.remove(first)
            trPr = tr.find(qn("w:trPr"))
            if trPr is None:
                trPr = OxmlElement("w:trPr")
                tr.insert(1 if tr.find(qn("w:tblPrEx")) is not None else 0, trPr)
            for tag in ("w:cantSplit",) + (("w:tblHeader",) if r == 0 else ()):
                if trPr.find(qn(tag)) is None:
                    trPr.append(OxmlElement(tag))
            for c, value in enumerate(values):
                tc = copy.deepcopy(first)
                tc.find(qn("w:tcPr")).find(qn("w:tcW")).set(qn("w:w"), str(widths[c]))
                p_el = tc.find(qn("w:p"))
                self.clear(p_el)
                paragraph = Paragraph(p_el, self.doc._body)
                if len(rows) <= 16:
                    paragraph.paragraph_format.keep_with_next = True
                if left[c] and r > 0:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                inline(paragraph, value, bold=(r == 0), size=size)
                tr.append(tc)
            tbl.append(tr)
        self.sect.addprevious(tbl)
        if spec_.get("note"):
            self.paragraph("MDPI_4.3_table_footer", spec_["note"])
        return label

    def figure(self, key):
        path, caption = FIGS[key]
        p = self.doc.add_paragraph(style="MDPI_5.2_figure")
        full = key in FULL_WIDTH_FIGURES
        p.paragraph_format.left_indent = Inches(0 if full else TEXT_INDENT / 1440)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Inches(7.0 if full else 5.3))
        cap = self.paragraph("MDPI_5.1_figure_caption")
        cap.add_run(f"Figure {key[3:]}. ").bold = True
        inline(cap, caption)
        if full:
            cap.paragraph_format.left_indent = Inches(0)

    def abbreviations(self, rows):
        tbl = copy.deepcopy(self.abbreviation_table)
        prototype = tbl.findall(qn("w:tr"))[0]
        for tr in tbl.findall(qn("w:tr")):
            tbl.remove(tr)
        for short, long in rows:
            tr = copy.deepcopy(prototype)
            for tc, value in zip(tr.findall(qn("w:tc")), (short, long)):
                p_el = tc.find(qn("w:p"))
                self.clear(p_el)
                Paragraph(p_el, self.doc._body).add_run(value)
            tbl.append(tr)
        self.sect.addprevious(tbl)

    # ---- document ----------------------------------------------------------------------------
    def build(self, source):
        global CITE
        blocks = [b.strip() for b in source.read_text(encoding="utf-8").split("\n\n") if b.strip()]
        refs = {}
        for b in blocks:
            if b.startswith("@REF "):
                key, text = b[5:].split("|", 1)
                refs[key.strip()] = " ".join(text.split())
        CITE = Citations(refs)
        meta = {"affiliations": []}
        counts = {"tables": [], "figures": []}
        for b in blocks:
            if b.startswith("@ABBREV"):
                rows = [line.split("\t", 1) for line in b.splitlines()[1:] if line.strip()]
                self.abbreviations(rows)
                continue
            b = " ".join(line.strip() for line in b.splitlines())
            if b.startswith("@TITLE "):
                meta["title"] = b[7:]
            elif b.startswith("@AUTHORS "):
                meta["authors"] = b[9:]
            elif b.startswith("@AFFIL "):
                mark, text = b[7:].split("|", 1)
                meta["affiliations"].append((mark.strip(), text.strip()))
            elif b.startswith("@CORRESP "):
                meta["correspondence"] = b[9:]
            elif b.startswith("@ABSTRACT "):
                meta["abstract"] = b[10:]
            elif b.startswith("@KEYWORDS "):
                meta["keywords"] = b[10:]
                self.front_matter(meta)
            elif b.startswith("@TABLE"):
                counts["tables"].append(self.table(b[1:]))
            elif b.startswith("@FIG"):
                self.figure(b[1:])
                counts["figures"].append(b[4:])
            elif b.startswith("@BACK "):
                label, text = b[6:].split(":", 1)
                p = self.paragraph("MDPI_6.2_back_matter")
                p.add_run(label + ":").bold = True
                inline(p, text)
            elif b.startswith("@REF "):
                continue
            elif b.startswith("### "):
                self.paragraph("MDPI_2.3_heading3", b[4:]).paragraph_format.keep_with_next = True
            elif b.startswith("## "):
                self.paragraph("MDPI_2.2_heading2", b[3:]).paragraph_format.keep_with_next = True
            elif b.startswith("# "):
                heading = b[2:]
                self.paragraph("MDPI_2.1_heading1", heading).paragraph_format.keep_with_next = True
                if heading == "References":
                    for key in CITE.order:
                        self.paragraph("MDPI_8.1_references", refs[key])
            elif b.startswith("The following abbreviations"):
                self.paragraph("MDPI_3.2_text_no_indent", b)
            else:
                self.paragraph("MDPI_3.1_text", b)
        counts["unused"] = [k for k in refs if k not in CITE.order]
        counts["references"] = len(CITE.order)
        return counts

    def save(self, output):
        if self.notes.getparent() is not None:
            self.body.remove(self.notes)
        self.sect.addprevious(self.notes)
        self.doc.save(output)


def build_letter(source, output):
    global CITE
    CITE = Citations({})
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.5))
    normal = doc.styles["Normal"]
    normal.font.name = "Palatino Linotype"
    normal.font.size = Pt(11)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Palatino Linotype")
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.15
    for b in [b.strip() for b in source.read_text(encoding="utf-8").split("\n\n") if b.strip()]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        inline(p, " ".join(line.strip() for line in b.splitlines()))
    props = doc.core_properties
    props.author = props.last_modified_by = props.comments = props.keywords = props.subject = ""
    props.title = "Cover letter"
    doc.save(output)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", type=Path, default=TEMPLATE)
    parser.add_argument("--out-dir", type=Path, default=OUT, help="folder for the two .docx files")
    args = parser.parse_args()

    MARKS.update(yellow=0, turquoise=0)
    builder = Builder(args.template)
    counts = builder.build(SRC)
    output = args.out_dir / "manuscript_data.docx"
    builder.save(output)
    print(f"wrote {output.name}: tables {counts['tables']}, figures {counts['figures']}, "
          f"references {counts['references']}")
    print(f"  abstract {builder.abstract_words} words (MDPI: about {ABSTRACT_MAX} at most)"
          + ("  <-- TOO LONG" if builder.abstract_words > ABSTRACT_MAX else ""))
    print(f"  still to fill: {MARKS['yellow']} yellow, {MARKS['turquoise']} turquoise")
    if counts["unused"]:
        print("  WARNING: references never cited:", counts["unused"])
    main_tables = [t for t in counts["tables"] if t.isdigit()]
    if main_tables != sorted(main_tables, key=int) or counts["figures"] != sorted(counts["figures"]):
        print("  WARNING: tables or figures out of order:", counts["tables"], counts["figures"])
    text = SRC.read_text(encoding="utf-8")
    for leftover in re.findall(r"\([A-Z][A-Za-z\- &.]+,? (?:19|20)\d\d\)|\bFig\. \d", text):
        print("  WARNING: author-year citation or 'Fig.' left in text:", leftover)

    MARKS.update(yellow=0, turquoise=0)
    letter = args.out_dir / "cover_letter_data.docx"
    build_letter(LETTER, letter)
    print(f"wrote {letter.name}: still to fill: {MARKS['yellow']} yellow, {MARKS['turquoise']} turquoise")

    failed = [t for t, ok in RES.CLAIMS if not ok]
    print(f"claims checked: {len(RES.CLAIMS)}, failed: {len(failed)}")
    for t in failed:
        print("  CLAIM NO LONGER HOLDS:", t)


if __name__ == "__main__":
    main()
