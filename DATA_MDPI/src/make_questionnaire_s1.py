"""Build Questionnaire S1 (teacher survey, Thai original with English translation) for the Data submission.

usage: python -I make_questionnaire_s1.py [path/to/teacher_survey.xlsx]

The original Google Form is not in the project folder, so the wording of every item is taken from the
column headings of the form's response export (RAW_DATA/ความคิดเห็นครู/teacher_survey_2026-11-05.xlsx),
which Google Forms writes verbatim. The script checks that each heading matches the Thai text below
before writing its translation, so a translation cannot drift from the form. Response options are the
answers that respondents gave. Not in the export, and therefore left in yellow for the authors to
complete from the original form: the form's title and introduction, the information given before the
consent question, the instructions of each section, the description and example task shown for each Bloom
level, answer options that no respondent chose, and the labels of the pairwise-comparison scale.
Writes ../Questionnaire_S1.docx. No response is copied into the document.
"""
import re
import sys
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

HERE = Path(__file__).resolve().parent
SURVEY = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / "RAW_DATA" / "ความคิดเห็นครู" / "teacher_survey_2026-11-05.xlsx"
OUT = HERE.parent / "Questionnaire_S1.docx"
FONT = "Tahoma"  # covers Thai and Latin script

SECTION1 = [  # (column, item, Thai as in the form, English, response format)
    (1, "Consent", "ท่านยินยอมเข้าร่วมตอบแบบสำรวจนี้หรือไม่", "Do you agree to take part in this survey?",
     "Single choice: ยินยอม (I agree); [[other option(s), e.g. ไม่ยินยอม (I do not agree)]]"),
    (2, "1.1", "1.1 ท่านเป็นครูคณิตศาสตร์ ป.6 ของนักเรียนที่ร่วมโครงการวิจัย ArKaMath หรือไม่",
     "Are you a Grade 6 mathematics teacher of the students taking part in the ArKaMath research project?",
     "Single choice: ใช่ (Yes); ไม่ใช่ (No); ไม่แน่ใจ (Not sure)"),
    (3, "1.2", "1.2 ประสบการณ์สอนคณิตศาสตร์ ป.6 (ปี)", "Experience teaching Grade 6 mathematics (years)",
     "Short text answer"),
    (4, "1.3", "1.3 ขนาดของโรงเรียนที่ท่านสอน", "Size of the school where you teach",
     "Single choice: เล็ก (Small); กลาง (Medium); ใหญ่ (Large)"),
    (5, "1.4", "1.4 นักเรียนในห้องที่ท่านสอนเป็นนักเรียนกลุ่มชาติพันธุ์ประมาณเท่าใด",
     "About what share of the students in the class you teach belong to ethnic groups?",
     "Single choice: น้อยกว่าครึ่ง (Less than half); ครึ่งหนึ่งขึ้นไป (Half or more); เกือบทั้งหมด (Almost all)"),
    (6, "1.5", "1.5 ท่านสื่อสารด้วยภาษาแม่ของนักเรียนส่วนใหญ่ในห้องได้หรือไม่",
     "Can you communicate in the home language of most students in your class?",
     "Single choice: ได้ดี (Well); ได้บ้าง (Somewhat); ไม่ได้ (No); นักเรียนส่วนใหญ่ใช้ภาษาไทยเป็นภาษาแม่ "
     "(Most students' home language is Thai)"),
    (7, "1.6", "1.6 ความเห็นของท่านในแบบสำรวจนี้มาจากแหล่งใด (เลือกได้หลายข้อ)",
     "Where do the views you give in this survey come from? (more than one answer allowed)",
     "Multiple choice: คะแนนสอบ (Test scores); การสังเกตในชั้นเรียน (Classroom observation); ผลงานนักเรียน "
     "(Students' work); การพูดคุยกับผู้ปกครอง (Talking with parents); การเยี่ยมบ้าน (Home visits); อื่น ๆ (Other)"),
    (8, "1.7", "1.7 ท่านเคยเห็นผลการวิเคราะห์ด้วย AI หรือสถิติ ว่าปัจจัยใดสัมพันธ์กับคะแนนของนักเรียนในโครงการนี้หรือไม่ "
               "(เช่น กราฟ SHAP หน้าสรุปของ ArKaMath หรือบทคัดย่อของงานวิจัยนี้)",
     "Have you seen results of AI or statistical analyses showing which factors are associated with the scores of "
     "students in this project (for example, SHAP graphs, the ArKaMath summary page, or the abstract of this research)?",
     "Single choice: เคย (Yes); ยังไม่เคย (Not yet); ไม่แน่ใจ (Not sure)"),
    (9, "1.8", "1.8 ท่านเป็นผู้วิจัยหรือผู้ช่วยวิจัยในโครงการนี้หรือไม่",
     "Are you a researcher or research assistant in this project?", "Single choice: ใช่ (Yes); ไม่ใช่ (No)"),
]
GROUPS = {  # Thai heading of a section 2 field (group name, then its factors) -> English
    "ลักษณะบุคคล เพศของนักเรียน": "Personal characteristics: student's sex",
    "ชาติพันธุ์และภาษา กลุ่มชาติพันธุ์ของนักเรียน, การเรียนภาษาจีนหลังเลิกเรียน":
        "Ethnicity and language: student's ethnic group, after-school Chinese lessons",
    "โรงเรียน ขนาดโรงเรียน, ความเพียงพอของ ICT และอินเทอร์เน็ตในโรงเรียน":
        "School: school size, adequacy of ICT and internet at the school",
    "โครงสร้างครอบครัว สถานภาพครอบครัว, ผู้ที่นักเรียนอาศัยอยู่ด้วย":
        "Family structure: family status, person the student lives with",
    "ที่อยู่อาศัยและการเดินทาง แหล่งไฟฟ้า, แหล่งน้ำดื่ม, วิธีเดินทางไปโรงเรียน":
        "Housing and travel: source of electricity, source of drinking water, mode of travel to school",
    "ผลการเรียนเดิม เกรดเฉลี่ย ป.5, เกรดคณิตศาสตร์ ป.5, เกรดภาษาไทย ป.5, คะแนนคัดกรองคณิตศาสตร์และภาษาไทย":
        "Prior achievement: Grade 5 grade point average, Grade 5 mathematics grade, Grade 5 Thai language grade, "
        "mathematics and Thai screening scores",
    "ฐานะครัวเรือน การศึกษาของผู้ปกครอง, รายได้ครัวเรือน, จำนวนสมาชิก, เครื่องใช้ในบ้าน":
        "Household socioeconomic status: parental education, household income, number of household members, "
        "household appliances",
}
GROUP_NAME = {"ลักษณะบุคคล": "Personal characteristics", "ชาติพันธุ์และภาษา": "Ethnicity and language",
              "โรงเรียน": "School", "โครงสร้างครอบครัว": "Family structure",
              "ที่อยู่อาศัยและการเดินทาง": "Housing and travel", "ผลการเรียนเดิม": "Prior achievement",
              "ฐานะครัวเรือน": "Household socioeconomic status"}
LEVELS = [("2.1", "Remembering"), ("2.2", "Understanding"), ("2.3", "Applying"), ("2.4", "Analyzing"),
          ("2.5", "Evaluating")]
SECTION4 = [(87, "4.1", "4.1 เหตุผลหรือตัวอย่างจากห้องเรียนที่ทำให้ท่านแบ่งคะแนนแบบนี้",
             "Reasons or examples from your classroom for dividing the points in this way"),
            (88, "4.2", "4.2 ปัจจัยอื่นที่ท่านคิดว่าสำคัญ แต่ไม่อยู่ในรายการ",
             "Other factors that you think are important but are not in the list"),
            (89, "4.3", "4.3 ข้อคำถามที่ไม่ชัดเจน", "Items that were unclear")]
TOKEN = re.compile(r"(\[\[.*?\]\])")


def fonts(run, size=None):
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    if size:
        run.font.size = Pt(size)
        szcs = OxmlElement("w:szCs")
        szcs.set(qn("w:val"), str(int(size * 2)))
        rpr.append(szcs)


def write(par, text, size=None, bold=False, italic=False):
    """Text with [[...]] parts in yellow (to be completed by the authors)."""
    for part in TOKEN.split(text):
        if not part:
            continue
        yellow = part.startswith("[[")
        run = par.add_run(part[2:-2] if yellow else part)
        run.bold, run.italic = bold or None, italic or None
        if yellow:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        fonts(run, size)


def heading(doc, text, size=11):
    p = doc.add_paragraph()
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(10), Pt(4)
    p.paragraph_format.keep_with_next = True
    write(p, text, size, bold=True)


def para(doc, text, size=10, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    write(p, text, size, italic=italic)
    return p


def table(doc, header, rows, widths):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.autofit = False
    for i, h in enumerate(header):
        t.rows[0].cells[i].text = ""
        write(t.rows[0].cells[i].paragraphs[0], h, 9, bold=True)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ""
            write(cells[i].paragraphs[0], v, 9)
    hdr = OxmlElement("w:tblHeader")
    hdr.set(qn("w:val"), "true")
    t.rows[0]._tr.get_or_add_trPr().append(hdr)
    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Cm(widths[i])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def check(columns, i, thai):
    if " ".join(str(columns[i]).split()) != " ".join(thai.split()):
        raise SystemExit(f"column {i} of the export does not match the expected item:\n  {columns[i]!r}\n  {thai!r}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cols = list(pd.read_excel(SURVEY, sheet_name=0, nrows=0).columns)
    if len(cols) != 90:
        raise SystemExit(f"expected 90 columns, found {len(cols)}")
    for i, _, thai, _, _ in SECTION1:
        check(cols, i, thai)
    block = cols[10:17]
    for b in range(5):  # five blocks with the same seven fields, numbered " 2" to " 5" after the first
        for j, h in enumerate(cols[10 + 7 * b:17 + 7 * b]):
            base = h if b == 0 else h.rsplit(" ", 1)[0]
            if base != block[j] or base not in GROUPS:
                raise SystemExit(f"section 2 field {h!r} is not in the expected order")
    pairs = []
    for k in range(21):
        a, b = cols[45 + 2 * k], cols[46 + 2 * k]
        m_a, m_b = re.match(r"(3\.\d+)\s+(.+?)\s+vs\s+(.+?)\s+\[(.+)\]$", a), re.match(r"(3\.\d+).*\[(.+)\]$", b)
        if not m_a or not m_b or m_a.group(1) != m_b.group(1) or m_a.group(4) != m_a.group(2) or m_b.group(2) != m_a.group(3):
            raise SystemExit(f"pairwise item {k + 1} has an unexpected form: {a!r} / {b!r}")
        pairs.append((m_a.group(1), m_a.group(2), m_a.group(3)))
    for i, _, thai, _ in SECTION4:
        check(cols, i, thai)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.0))
    props = doc.core_properties
    props.author = props.last_modified_by = props.comments = props.keywords = ""
    props.title = "Questionnaire S1"

    p = doc.add_paragraph()
    write(p, "Questionnaire S1. Survey of teachers on the importance of seven groups of student factors", 13, bold=True)
    para(doc, "Supplementary material to: Reweighting or Augmenting? Two Routes for Bringing Teacher Knowledge into "
              "Data for Predicting Mathematics Achievement. *Data*".replace("*", ""), 10, italic=True)
    para(doc, "[[Note for the authors, to be deleted before submission: the original Google Form was not in the project "
              "folder, so the wording below is taken from the column headings of the form's response export "
              "(teacher_survey_2026-11-05.xlsx), which reproduce each item verbatim, and the response options are the "
              "answers that respondents gave. Please complete the yellow parts from the original form, or replace this "
              "document with a printout of the form and its translation.]]", 9)
    para(doc, "The survey was administered in Thai as a Google Form between 29 October and 5 November 2026. Each item "
              "is given in the original Thai, followed by an English translation. Grade 6 refers to the sixth year of "
              "Thai primary school (ป.6); Grade 5 is ป.5.")
    para(doc, "[[Title and introduction of the form, and the information given to teachers before the consent question.]]")

    heading(doc, "Consent and Section 1. About the respondent")
    para(doc, "[[Instructions of Section 1, if any.]]")
    table(doc, ["Item", "Thai (original)", "English translation", "Response format"],
          [[item, thai, en, fmt] for _, item, thai, en, fmt in SECTION1], [1.6, 5.6, 5.0, 4.8])

    heading(doc, "Section 2. Allocation of 100 points among the seven factor groups at each Bloom level")
    para(doc, "Teachers divided 100 points among the seven factor groups according to how strongly each group is "
              "associated with Grade 6 mathematics achievement at the level concerned. The same seven fields, in the "
              "fixed order below, were repeated for each of the five levels; each field was a short-answer box, and "
              "the form did not check that the points summed to 100.")
    para(doc, "[[Instructions of Section 2, verbatim in Thai.]]")
    table(doc, ["Order", "Field (Thai, original)", "English translation"],
          [[str(j + 1), g, GROUPS[g]] for j, g in enumerate(block)], [1.4, 8.0, 7.6])
    table(doc, ["Item", "Bloom level", "Description and example task shown in the form"],
          [[n, lv, f"[[Thai description and example task for {lv}, with translation.]]"] for n, lv in LEVELS],
          [1.4, 3.2, 12.4])

    heading(doc, "Section 3. Pairwise comparisons of the factor groups (overall)")
    para(doc, "Each of the 21 pairs of groups was presented as a grid with one row for each group of the pair, and "
              "respondents marked a point on a scale in each row. The recorded answers are the numbers 1 to 8 and the "
              "sign \"=\". [[Scale points and their labels as shown in the form, and the instructions of Section 3.]]")
    table(doc, ["Item", "Pair (Thai, original)", "English translation"],
          [[n, f"{a} vs {b}", f"{GROUP_NAME[a]} vs {GROUP_NAME[b]}"] for n, a, b in pairs], [1.4, 8.0, 7.6])

    heading(doc, "Section 4. Open questions")
    para(doc, "[[Instructions of Section 4, if any.]]")
    table(doc, ["Item", "Thai (original)", "English translation", "Response format"],
          [[item, thai, en, "Long text answer [[confirm]]"] for _, item, thai, en in SECTION4], [1.4, 6.0, 5.8, 3.8])

    doc.save(OUT)
    yellow = sum(1 for p in doc.paragraphs for r in p.runs if r.font.highlight_color == WD_COLOR_INDEX.YELLOW) + \
        sum(1 for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs for r in p.runs
            if r.font.highlight_color == WD_COLOR_INDEX.YELLOW)
    print(f"wrote {OUT.name}: {len(SECTION1)} items in consent and section 1, 7 fields x 5 levels in section 2, "
          f"{len(pairs)} pairs in section 3, {len(SECTION4)} open questions; yellow parts to complete: {yellow}")


if __name__ == "__main__":
    main()
