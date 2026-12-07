"""Build the working draft and the submission files from manuscript.md.

usage: python -I build_docx.py [draft.docx]

Writes the working draft (with the note, the highlights, and grey values) and, in ../submission_CAEAI,
the files for Computers and Education: Artificial Intelligence, which uses double-anonymized review:
manuscript_anonymized.docx (no note, no highlights, no grey, empty document metadata), title_page.docx
(from title_page.md), highlights.docx, and cover_letter.docx (from cover_letter.md).

Markup in the .md files: "# ", "## ", "### " headings; blank-line separated paragraphs;
[[missing information]] in yellow; {{detail to confirm}} in turquoise; <<key>> a value from
values.py (grey in the draft); **bold**; *italic*; _{subscript}; @TITLE, @NOTE, @TABLEn and @FIGn lines;
an @HIGHLIGHTS block with one highlight per line. Tables are numbered by n, so the text must cite them in
that order. Paragraphs under "# References" get a hanging indent. Every claim in values.CLAIMS that no
longer holds is printed, and so is every yellow or turquoise mark left in a submission file.
Adapted from D:\\ka\\paperQ1\\manuscript\\src\\build_docx.py.
"""
import importlib.util
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
SRC = HERE / "manuscript.md"
DST = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "Arkamath_teacher_knowledge_draft6.docx"
SUBDIR = HERE.parent / "submission_CAEAI"
FIGDIR = HERE.parents[1] / "results" / "07_figures_tables"
FONT = "Times New Roman"
TOKEN = re.compile(r"(\[\[.*?\]\]|\{\{.*?\}\}|<<[^<>]+>>|\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]*\})")
SPECIAL = {"!grey": "Grey text marks values filled in automatically from the analysis outputs."}
GREY = WD_COLOR_INDEX.GRAY_25  # set to None for the submission files
MARKS = {"yellow": 0, "turquoise": 0}  # marks rendered in the current document
HIGHLIGHT_MAX = 85  # characters per highlight, including spaces (Elsevier)

spec = importlib.util.spec_from_file_location("values", HERE / "values.py")
RES = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RES)

FIGS = {
    "FIG1": (FIGDIR / "fig_model_rmse.png",
             "Cross-validated RMSE of the eleven models for the total score, on a 0–100 scale (mean and SD over 25 outer "
             "folds). Reweighted models change the columns of the data, augmented models add synthetic rows, and M4 "
             "rescales the output of M1. The dashed line marks M1."),
    "FIG2": (FIGDIR.parent / "08_weight_null" / "fig_weight_null.png",
             "RMSE of nearest-neighbour prediction of the total score with 1,000 random weight vectors, (a) drawn "
             "uniformly over the seven groups and (b) with prior achievement fixed at the teachers' weight and the rest "
             "divided at random among the other six groups. Vertical lines mark equal weights (M2-U), the teachers' "
             "weights (M2-T), the elastic net's importance shares (M2-S), and weights learned from the outcome (M2-L). "
             "The random vectors are evaluated on the outer test folds and serve only as reference points."),
    "FIG3": (FIGDIR / "fig_synthetic_and_size.png",
             "(a) RMSE of the total score by the number of synthetic records added, as a share of the real training "
             "records, for M3-U and M3-T, with M1 for reference. (b) RMSE of the total score by the share of each "
             "training fold used, for the data-driven model, the two reweighted learners, and the augmented elastic net."),
    "FIG4": (FIGDIR / "fig_teacher_vs_model.png",
             "Teachers' weights and model-derived importance of the seven factor groups, for the total score and the "
             "five Bloom levels. Points show the mean weight given by the Grade 6 mathematics teachers (n = 12) and by "
             "other teachers (n = 75), with 95% bootstrap intervals, and the grouped SHAP share of M1 averaged over 25 "
             "test folds."),
}

TABLES = {
    "TABLE2": {
        "caption": "Factor groups and coding.",
        "widths": [3.4, 6.4, 6.2],
        "header": ["Group", "Factors (code)", "Coding"],
        "rows": [
            ["G1 Prior achievement",
             "Grade point average across subjects, Grade 5 (X2); mathematics grade, Grade 5 (X3); Thai language grade, "
             "Grade 5 (X4); mathematics screening score (X5); Thai language screening score (X6)",
             "Grades 0–4; screening scores 0–100, obtained in Grade 5"],
            ["G2 Personal characteristics", "Sex (X1)", "1 = male, 2 = female"],
            ["G3 Household socioeconomic status",
             "Parental education (X7); household income (X8); household size (X11); household owns a computer, an air "
             "conditioner, a flat-screen television, a washing machine, and a refrigerator (X15.1–X15.5)",
             "X7: 1 = no schooling to 6 = bachelor's degree or higher; X8: monthly income in baht, log-transformed; "
             "X11: number of persons including the student; X15: 1 = owned, 0 = not owned"],
            ["G4 Housing and travel",
             "Source of electricity (X13); source of drinking water (X14); mode of travel to school (X16)",
             "X13: 1 = none, 2 = generator or solar, 3 = grid; X14: bottled or vending-machine water, tap water, well "
             "water, rain or mountain-stream water, nominal; X16: six modes from walking to motorcycle taxi, nominal"],
            ["G5 Family structure", "Family status (X9); person the student lives with (X10)",
             "Both nominal. X9: 1 = parents living together, 2 = parents living apart, 3 = parents divorced, "
             "4 = father deceased or missing (three further categories on the data collection form, mother "
             "deceased or missing, both parents deceased or missing, and abandoned by a parent, did not occur); "
             "X10: father or mother, relatives, alone, guardian or employer, dormitory or foundation (no student "
             "lived alone)"],
            ["G6 Ethnicity and language", "Ethnic group (X17); after-school Chinese lessons (X18)",
             "X17: Akha, Lahu, Chinese Haw, Tai Yai, other (Hmong, Lisu, and Mien merged into other), nominal; "
             "X18: 1 = yes, 2 = no"],
            ["G7 School", "School size (X19); adequacy of school ICT resources (X20)",
             "X19: 1 = small, 2 = medium, 3 = large; X20: 1 = inadequate without internet, 2 = inadequate with "
             "internet, 3 = adequate with internet"],
        ],
        "note": "The seven groups are the groups that teachers weighted in the survey. Toilet facilities at home (X12) "
                "were recorded but not used because they were not part of these groups.",
    },
    "TABLE3": {
        "caption": "Models compared.",
        "widths": [1.6, 6.6, 3.0, 4.8],
        "header": ["Model", "Method", "Group weights", "Role"],
        "rows": [
            ["B0", "Mean of the training fold", "–", "Baseline"],
            ["B1", "Elastic net on prior achievement (G1)", "–", "Value of the other groups"],
            ["M1", "Elastic net on all seven groups", "Learned from data", "Data-driven model"],
            ["M2-U", "Nearest neighbours, group-averaged Gower distance", "Equal (1/7)", "Control for M2-T"],
            ["M2-T", "Nearest neighbours, group-averaged Gower distance", "Teachers", "Reweighting, kNN (RQ1)"],
            ["M2-G1", "As M2, all weight on prior achievement", "G1 only", "Comparator for M2-T"],
            ["M2-S", "As M2, weights = M1's group shares in the training fold", "From data", "Comparator for M2-T"],
            ["M2-L", "As M2, weights and k chosen by inner CV from 301 candidates", "Learned from data", "Comparator for M2-T"],
            ["M5-U", "M1 on columns scaled by w_{g}/p_{g}", "Equal (1/7)", "Control for M5-T"],
            ["M5-T", "M1 on columns scaled by w_{g}/p_{g}", "Teachers", "Reweighting, elastic net (RQ1, RQ3)"],
            ["M3-U", "M1 trained with synthetic records scored by M2-U", "Equal (1/7)", "Control for M3-T"],
            ["M3-T", "M1 trained with synthetic records scored by M2-T", "Teachers", "Augmentation, elastic net (RQ2, RQ3)"],
            ["M4-U", "M1 with group contributions rescaled", "Equal (1/7)", "Control for M4-T"],
            ["M4-T", "M1 with group contributions rescaled", "Teachers", "Output rescaling (reference)"],
        ],
        "note": "Reweighting changes the columns of the data and augmentation adds rows; M4 changes the output of a "
                "fitted model. Teacher weights are specific to each outcome: the five Bloom-level weights for the "
                "Bloom-level scores and their mean for the total score. w_{g} is the weight of group g and p_{g} its "
                "number of variables. M5 and the comparators M2-G1, M2-S, and M2-L were added after the main results "
                "were known.",
    },
}
TABLES |= RES.TABLES


def add_runs(par, text, size=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        mark = None
        if part.startswith("[[") and part.endswith("]]"):
            part, mark = part[2:-2], WD_COLOR_INDEX.YELLOW
            MARKS["yellow"] += 1
        elif part.startswith("{{") and part.endswith("}}"):
            part, mark = part[2:-2], WD_COLOR_INDEX.TURQUOISE
            MARKS["turquoise"] += 1
        elif part.startswith("<<") and part.endswith(">>"):
            key = part[2:-2]
            if key not in SPECIAL and key not in RES.V:
                raise SystemExit(f"no value for <<{key}>>")
            value = SPECIAL.get(key) or RES.V[key]
            if "*" in value:  # values such as "*p* < .001" carry their own italics
                for sub in TOKEN.split(value):
                    if sub:
                        r = par.add_run(sub[1:-1] if sub.startswith("*") and sub.endswith("*") else sub)
                        r.italic = sub.startswith("*") and sub.endswith("*") or None
                        if GREY:
                            r.font.highlight_color = GREY
                        if size:
                            r.font.size = Pt(size)
                continue
            part, mark = value, GREY
        italic = sub = bold = False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, bold = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, italic = part[1:-1], True
        elif part.startswith("_{") and part.endswith("}"):
            part, sub = part[2:-1], True
        run = par.add_run(part)
        run.bold = bold or None
        run.italic = italic or None
        run.font.subscript = sub or None
        if mark:
            run.font.highlight_color = mark
        if size:
            run.font.size = Pt(size)


def add_table(doc, key):
    spec_ = TABLES[key]
    label = key[5:]  # "6", or "A1" for an appendix table
    number = int(label) if label.isdigit() else None
    cap = doc.add_paragraph()
    cap.paragraph_format.keep_with_next = True
    r = cap.add_run(f"Table {label}. ")
    r.bold = True
    add_runs(cap, spec_["caption"])
    size = spec_.get("size", 10)
    ncol = len(spec_["header"])
    table = doc.add_table(rows=1, cols=ncol)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, h in enumerate(spec_["header"]):
        cell = table.rows[0].cells[i]
        cell.text = ""
        add_runs(cell.paragraphs[0], h, size=size)
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for row in spec_["rows"]:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            add_runs(cells[i].paragraphs[0], text, size=size)
    hdr = OxmlElement("w:tblHeader")
    hdr.set(qn("w:val"), "true")
    table.rows[0]._tr.get_or_add_trPr().append(hdr)
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Cm(spec_["widths"][i])
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(2)
    for i, col in enumerate(table.columns):
        col.width = Cm(spec_["widths"][i])
    note = doc.add_paragraph()
    note.paragraph_format.line_spacing = 1.0
    lead = note.add_run("Note. ")
    lead.italic = True
    lead.font.size = Pt(10)
    add_runs(note, spec_["note"], size=10)
    return number


def add_figure(doc, key):
    path, caption = FIGS[key]
    pic = doc.add_paragraph()
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.keep_with_next = True
    pic.add_run().add_picture(str(path), width=Cm(16))
    cap = doc.add_paragraph()
    cap.paragraph_format.line_spacing = 1.0
    r = cap.add_run(f"Fig. {key[3:]}. ")
    r.bold = True
    r.font.size = Pt(10)
    add_runs(cap, caption, size=10)
    return int(key[3:])


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)


def line_numbers(section):
    ln = OxmlElement("w:lnNumType")
    ln.set(qn("w:countBy"), "1")
    ln.set(qn("w:restart"), "continuous")
    ln.set(qn("w:distance"), "283")
    section._sectPr.append(ln)


def boxed(par):
    ppr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "4")
        e.set(qn("w:color"), "808080")
        bdr.append(e)
    ppr.append(bdr)


def new_doc(numbered_lines=True):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.5))
    page_number_footer(sec)
    if numbered_lines:
        line_numbers(sec)
    cp = doc.core_properties  # python-docx fills in its own author; reviewers must not see any
    cp.author = cp.last_modified_by = cp.comments = cp.keywords = cp.subject = cp.title = ""
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for name, size, italic in (("Heading 1", 13, False), ("Heading 2", 12, False), ("Heading 3", 12, True)):
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.italic = italic
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
        st.element.rPr.rFonts.set(qn("w:hAnsiTheme"), "")
        st.element.rPr.rFonts.set(qn("w:ascii"), FONT)
        st.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
    return doc


def render(doc, src, mode):
    """Render an .md file. mode: "draft" (everything), "anon" (no note, no highlights), "plain"."""
    MARKS.update(yellow=0, turquoise=0)
    blocks = [b.strip() for b in src.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    in_refs, tables, figs, abstract_words, main_words, highlights = False, [], [], 0, 0, []
    section = top = ""
    for b in blocks:
        if b.startswith("@HIGHLIGHTS"):
            highlights = [line.strip() for line in b.splitlines()[1:] if line.strip()]
            if mode == "draft":
                p = doc.add_paragraph()
                p.add_run("Highlights").bold = True
                for h in highlights:
                    add_runs(doc.add_paragraph(style="List Bullet"), h)
            continue
        b = " ".join(line.strip() for line in b.splitlines())
        if b.startswith("@NOTE ") and mode != "draft":
            continue
        if b.startswith("@TITLE "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(b[7:])
            r.bold = True
            r.font.size = Pt(14)
        elif b.startswith("@NOTE "):
            p = doc.add_paragraph()
            boxed(p)
            p.paragraph_format.line_spacing = 1.15
            add_runs(p, b[6:], size=10)
        elif b.startswith("@TABLE"):
            number = add_table(doc, b[1:])
            if number is not None:  # appendix tables are numbered separately
                tables.append(number)
        elif b.startswith("@FIG"):
            figs.append(add_figure(doc, b[1:]))
        elif b.startswith("#"):
            level = len(b) - len(b.lstrip("#"))
            section = b[level:].strip()
            if level == 1:
                top = section
            doc.add_heading(section, level=level)
            in_refs = section == "References"
        else:
            p = doc.add_paragraph()
            if in_refs:
                p.paragraph_format.left_indent = Cm(1.27)
                p.paragraph_format.first_line_indent = Cm(-1.27)
            add_runs(p, b)
            if section == "Abstract" and not b.startswith("**"):
                abstract_words += len(p.text.split())
            if re.match(r"\d+\. ", top):  # numbered sections 1 to 7, without tables and captions
                main_words += len(p.text.split())
    return dict(tables=tables, figs=figs, abstract_words=abstract_words, main_words=main_words,
                highlights=highlights, marks=dict(MARKS))


def report(path, doc, stats):
    words = sum(len(p.text.split()) for p in doc.paragraphs)
    left = stats["marks"]
    print(f"wrote {path.name}: {words:,} words in paragraphs; still to fill: {left['yellow']} yellow, "
          f"{left['turquoise']} turquoise")


def main():
    global GREY
    sys.stdout.reconfigure(encoding="utf-8")

    doc = new_doc()
    s = render(doc, SRC, "draft")
    doc.save(DST)
    report(DST, doc, s)
    tables, figs = s["tables"], s["figs"]
    print(f"  {len(tables)} tables, {len(figs)} figures; abstract {s['abstract_words']} words (limit 250); "
          f"main text (Sections 1-7) {s['main_words']:,} words")
    if tables != sorted(tables) or figs != sorted(figs):
        print("WARNING: tables or figures are not placed in numeric order:", tables, figs)
    hl = s["highlights"]
    long_ = [h for h in hl if len(h) > HIGHLIGHT_MAX]
    print(f"  highlights: {len(hl)} (3-5 allowed), longest {max(map(len, hl))} characters "
          f"(limit {HIGHLIGHT_MAX})")
    if not 3 <= len(hl) <= 5 or long_:
        print("WARNING: highlights break the journal's limits:", long_)

    GREY = None
    SUBDIR.mkdir(exist_ok=True)
    for name, src, mode, numbered in (("manuscript_anonymized.docx", SRC, "anon", True),
                                      ("title_page.docx", HERE / "title_page.md", "plain", False),
                                      ("cover_letter.docx", HERE / "cover_letter.md", "plain", False)):
        doc = new_doc(numbered)
        stats = render(doc, src, mode)
        doc.save(SUBDIR / name)
        report(SUBDIR / name, doc, stats)
    doc = new_doc(False)
    MARKS.update(yellow=0, turquoise=0)
    doc.add_paragraph().add_run("Highlights").bold = True
    for h in hl:
        add_runs(doc.add_paragraph(style="List Bullet"), h)
    doc.save(SUBDIR / "highlights.docx")
    report(SUBDIR / "highlights.docx", doc, dict(marks=dict(MARKS)))

    failed = [text for text, ok in RES.CLAIMS if not ok]
    print(f"claims checked: {len(RES.CLAIMS)}, failed: {len(failed)}")
    for text in failed:
        print("  CLAIM NO LONGER HOLDS:", text)


if __name__ == "__main__":
    main()
