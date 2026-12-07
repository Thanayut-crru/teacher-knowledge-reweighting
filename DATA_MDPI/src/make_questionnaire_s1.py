"""Build Questionnaire S1 (teacher survey, Thai original with English translation) for the Data submission.

usage: python -I make_questionnaire_s1.py [survey_form.json] [teacher_survey.xlsx]

Source: survey_form.json, the complete structure of the Google Form as published (form title and
description, sections and their instructions, every item, its options, whether it was required, grid rows
and columns), extracted on 7 Dec 2026 by extract_form.py from https://forms.gle/9VkEa78xYNyBrucf7. Every
Thai text in the form must have an English translation in EN below, or the script stops, so nothing in the
form is left out. If the response export is present (RAW_DATA, not in the repository), the script also
checks that its column headings match the items of the form. Writes ../Questionnaire_S1.docx; no response
is copied into it. (Version of 2 Dec 2026, built from the response export alone, replaced on 7 Dec 2026.)
"""
import json
import sys
from pathlib import Path

import pandas as pd
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
FORM = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "survey_form.json"
EXPORT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parents[1] / "RAW_DATA" / "ความคิดเห็นครู" / "teacher_survey_2026-11-05.xlsx"
OUT = HERE.parent / "Questionnaire_S1.docx"
FONT = "Tahoma"  # covers Thai and Latin script

GROUP_EN = {"ลักษณะบุคคล": "Personal characteristics", "ชาติพันธุ์และภาษา": "Ethnicity and language",
            "โรงเรียน": "School", "โครงสร้างครอบครัว": "Family structure",
            "ที่อยู่อาศัยและการเดินทาง": "Housing and travel", "ผลการเรียนเดิม": "Prior achievement",
            "ฐานะครัวเรือน": "Household socioeconomic status"}
FACTORS_EN = {"เพศของนักเรียน": "student's sex",
              "กลุ่มชาติพันธุ์ของนักเรียน, การเรียนภาษาจีนหลังเลิกเรียน": "student's ethnic group, after-school Chinese lessons",
              "ขนาดโรงเรียน, ความเพียงพอของ ICT และอินเทอร์เน็ตในโรงเรียน": "school size, adequacy of ICT and internet at the school",
              "สถานภาพครอบครัว, ผู้ที่นักเรียนอาศัยอยู่ด้วย": "family status, person the student lives with",
              "แหล่งไฟฟ้า, แหล่งน้ำดื่ม, วิธีเดินทางไปโรงเรียน": "source of electricity, source of drinking water, mode of travel to school",
              "เกรดเฉลี่ย ป.5, เกรดคณิตศาสตร์ ป.5, เกรดภาษาไทย ป.5, คะแนนคัดกรองคณิตศาสตร์และภาษาไทย":
                  "Grade 5 grade point average, Grade 5 mathematics grade, Grade 5 Thai language grade, mathematics and Thai screening scores",
              "การศึกษาของผู้ปกครอง, รายได้ครัวเรือน, จำนวนสมาชิก, เครื่องใช้ในบ้าน":
                  "parental education, household income, number of household members, household appliances"}
EN = {
    # title and description of the form
    "แบบสำรวจความเห็นของครูต่อปัจจัยที่สัมพันธ์กับผลการเรียนคณิตศาสตร์รายระดับการคิดของบลูม":
        "Survey of teachers' views on factors associated with mathematics achievement at each level of thinking in Bloom's taxonomy",
    "การพัฒนาการเรียนรู้เฉพาะบุคคลด้วยปัญญาประดิษฐ์เชิงอธิบายได้ตามกรอบอนุกรมวิธานของบลูม ในเรื่องจำนวนและการดำเนินการ สำหรับนักเรียนประถมศึกษา":
        "Personalized learning with explainable artificial intelligence within the framework of Bloom's taxonomy, on numbers "
        "and operations, for primary school students [title of the research project]",
    "คำชี้แจง": "Instructions",
    "แบบสำรวจนี้ถามความเห็นจากประสบการณ์ของท่านว่า ปัจจัยด้านนักเรียน ครอบครัว และโรงเรียน สัมพันธ์กับผลการเรียนคณิตศาสตร์ ป.6 ในแต่ละระดับการคิดมากน้อยเพียงใด ไม่มีคำตอบถูกหรือผิด ใช้เวลาประมาณ 15 นาที":
        "This survey asks for your views, based on your experience, on how strongly factors related to students, families, "
        "and schools are associated with Grade 6 mathematics achievement at each level of thinking. There are no right or "
        "wrong answers. It takes about 15 minutes.",
    "แบบสำรวจไม่เก็บชื่อของท่านหรือชื่อโรงเรียน คำตอบบันทึกเป็นไฟล์ในเครื่องของท่าน แล้วท่านส่งไฟล์นั้นให้ผู้วิจัย การเข้าร่วมเป็นไปโดยสมัครใจ และหยุดตอบได้ทุกเมื่อ":
        "The survey does not collect your name or the name of your school. Your answers are saved as a file on your device, "
        "and you send that file to the researcher. Participation is voluntary, and you may stop answering at any time.",
    "โปรดตอบจากประสบการณ์ของท่านเอง ก่อนดูผลการวิเคราะห์ใด ๆ ของโครงการ คะแนนในแบบสำรวจนี้หมายถึงความสัมพันธ์ของปัจจัยกับผลการเรียน ไม่ได้หมายถึงความสามารถของนักเรียนกลุ่มใด":
        "Please answer from your own experience, before looking at any analysis results of the project. The points in this "
        "survey refer to how strongly a factor is associated with achievement, not to the ability of any group of students.",
    "เลขรับรองจริยธรรม: รอเลขรับรอง": "Ethics approval number: pending",
    # consent and section 1
    "ท่านยินยอมเข้าร่วมตอบแบบสำรวจนี้หรือไม่": "Do you agree to take part in this survey?",
    "ยินยอม": "I agree", "ไม่ยินยอม": "I do not agree",
    "ส่วนที่ 1": "Section 1", "ข้อมูลทั่วไป": "General information",
    "1.1 ท่านเป็นครูคณิตศาสตร์ ป.6 ของนักเรียนที่ร่วมโครงการวิจัย ArKaMath หรือไม่":
        "1.1 Are you a Grade 6 mathematics teacher of the students taking part in the ArKaMath research project?",
    "ใช่": "Yes", "ไม่ใช่": "No", "ไม่แน่ใจ": "Not sure",
    "1.2 ประสบการณ์สอนคณิตศาสตร์ ป.6 (ปี)": "1.2 Experience teaching Grade 6 mathematics (years)",
    "1.3 ขนาดของโรงเรียนที่ท่านสอน": "1.3 Size of the school where you teach",
    "เล็ก": "Small", "กลาง": "Medium", "ใหญ่": "Large",
    "1.4 นักเรียนในห้องที่ท่านสอนเป็นนักเรียนกลุ่มชาติพันธุ์ประมาณเท่าใด":
        "1.4 About what share of the students in the class you teach belong to ethnic groups?",
    "ไม่มี": "None", "น้อยกว่าครึ่ง": "Less than half", "ครึ่งหนึ่งขึ้นไป": "Half or more", "เกือบทั้งหมด": "Almost all",
    "1.5 ท่านสื่อสารด้วยภาษาแม่ของนักเรียนส่วนใหญ่ในห้องได้หรือไม่":
        "1.5 Can you communicate in the home language of most students in your class?",
    "ได้ดี": "Well", "ได้บ้าง": "Somewhat", "ไม่ได้": "No",
    "นักเรียนส่วนใหญ่ใช้ภาษาไทยเป็นภาษาแม่": "Most students' home language is Thai",
    "1.6 ความเห็นของท่านในแบบสำรวจนี้มาจากแหล่งใด (เลือกได้หลายข้อ)":
        "1.6 Where do the views you give in this survey come from? (more than one answer allowed)",
    "คะแนนสอบ": "Test scores", "การสังเกตในชั้นเรียน": "Classroom observation", "ผลงานนักเรียน": "Students' work",
    "การพูดคุยกับผู้ปกครอง": "Talking with parents", "การเยี่ยมบ้าน": "Home visits", "อื่น ๆ": "Other",
    "1.7 ท่านเคยเห็นผลการวิเคราะห์ด้วย AI หรือสถิติ ว่าปัจจัยใดสัมพันธ์กับคะแนนของนักเรียนในโครงการนี้หรือไม่ (เช่น กราฟ SHAP หน้าสรุปของ ArKaMath หรือบทคัดย่อของงานวิจัยนี้)":
        "1.7 Have you seen results of AI or statistical analyses showing which factors are associated with the scores of "
        "students in this project (for example, SHAP graphs, the ArKaMath summary page, or the abstract of this research)?",
    "ยังไม่เคย": "Not yet", "เคย": "Yes",
    "1.8 ท่านเป็นผู้วิจัยหรือผู้ช่วยวิจัยในโครงการนี้หรือไม่": "1.8 Are you a researcher or research assistant in this project?",
    # section 2
    "ส่วนที่ 2 แบ่ง 100 คะแนนในแต่ละระดับการคิด": "Section 2. Divide 100 points at each level of thinking",
    "ในแต่ละระดับการคิด โปรดแบ่ง 100 คะแนนให้ 7 กลุ่มปัจจัย ตามที่ท่านเห็นว่าแต่ละกลุ่มสัมพันธ์กับผลการเรียนในระดับนั้นมากเพียงใด กลุ่มที่สัมพันธ์มากให้คะแนนมาก กลุ่มที่ไม่สัมพันธ์ให้ 0 ได้ ผลรวมต้องเท่ากับ 100 พอดี":
        "For each level of thinking, please divide 100 points among the seven factor groups according to how strongly you "
        "think each group is associated with achievement at that level. Give more points to a group that is more strongly "
        "associated; a group that is not associated may receive 0. The total must be exactly 100.",
    "แต่ละระดับการคิดอาจได้การแบ่งต่างกันหรือเหมือนกันก็ได้ ตามที่ท่านเห็นจริง":
        "The division may differ between levels or be the same, as you actually see it.",
    "2.1 ระดับจำ (Remembering)": "2.1 Remembering",
    "ระลึกข้อเท็จจริง นิยาม หรือสูตร เช่น บอกความหมายของเศษส่วน หรือบอกสูตรหาร้อยละ":
        "Recall facts, definitions, or formulas, for example, state the meaning of a fraction or the formula for a percentage.",
    "2.2 ระดับเข้าใจ (Understanding)": "2.2 Understanding",
    "อธิบาย แปลความ หรือเปรียบเทียบ เช่น อธิบายว่าทำไม 0.5 เท่ากับ 1/2":
        "Explain, interpret, or compare, for example, explain why 0.5 equals 1/2.",
    "2.3 ระดับประยุกต์ใช้ (Applying)": "2.3 Applying",
    "ใช้วิธีหรือสูตรแก้โจทย์ที่คุ้นเคย เช่น หาร้อยละของจำนวนที่กำหนด":
        "Use a method or formula to solve a familiar problem, for example, find a percentage of a given number.",
    "2.4 ระดับวิเคราะห์ (Analysing)": "2.4 Analysing",
    "แยกส่วนโจทย์ หาความสัมพันธ์ และเลือกวิธี เช่น โจทย์ปัญหาหลายขั้นตอน":
        "Break a problem into parts, find relationships, and choose a method, for example, a multi-step word problem.",
    "2.5 ระดับประเมินค่า (Evaluating)": "2.5 Evaluating",
    "ตัดสินความถูกต้องของคำตอบหรือวิธีคิดพร้อมเหตุผล เช่น ตรวจว่าวิธีของเพื่อนถูกหรือไม่":
        "Judge with reasons whether an answer or a way of thinking is correct, for example, check whether a classmate's "
        "method is right.",
    # section 3
    "ส่วนที่ 3 เปรียบเทียบกลุ่มปัจจัยทีละคู่ (ภาพรวม)": "Section 3. Compare the factor groups in pairs (overall)",
    "ในแต่ละคู่ โปรดเลือกว่ากลุ่มใดสัมพันธ์กับผลการเรียนคณิตศาสตร์ ป.6 โดยรวมมากกว่า และมากกว่าเพียงใด เลือกช่องที่อยู่ฝั่งกลุ่มที่ท่านเห็นว่าสัมพันธ์มากกว่า ช่องกลาง (=) คือสัมพันธ์เท่ากัน":
        "For each pair, please choose which group is more strongly associated with Grade 6 mathematics achievement overall, "
        "and by how much. Choose a box on the side of the group that you think is more strongly associated; the middle box "
        "(=) means equally associated.",
    "3 = มากกว่าเล็กน้อย · 5 = มากกว่าชัดเจน · 7 = มากกว่ามาก · 9 = มากกว่าที่สุด":
        "3 = slightly more · 5 = clearly more · 7 = much more · 9 = most strongly more",
    # section 4
    "ส่วนที่ 4": "Section 4",
    "ความเห็นเพิ่มเติม (ไม่บังคับ) โปรดอย่าระบุชื่อนักเรียน ชื่อครู หรือชื่อโรงเรียน":
        "Additional comments (optional). Please do not give the names of students, teachers, or schools.",
    "4.1 เหตุผลหรือตัวอย่างจากห้องเรียนที่ทำให้ท่านแบ่งคะแนนแบบนี้":
        "4.1 Reasons or examples from your classroom for dividing the points in this way",
    "4.2 ปัจจัยอื่นที่ท่านคิดว่าสำคัญ แต่ไม่อยู่ในรายการ": "4.2 Other factors that you think are important but are not in the list",
    "4.3 ข้อคำถามที่ไม่ชัดเจน": "4.3 Items that were unclear",
}
TYPE_EN = {"short": "Short answer", "paragraph": "Long answer", "choice": "Single choice", "checkbox": "Checkboxes",
           "grid": "Grid, one answer per row"}


def norm(s):
    return " ".join((s or "").split())


def en(th):
    """English for a Thai text of the form; group headings and group lists are composed from their parts."""
    t = norm(th)
    if t in EN:
        return EN[t]
    for g, ge in GROUP_EN.items():
        if t == g:
            return ge
        for f, fe in FACTORS_EN.items():
            if t == f"{g} {f}":
                return f"{ge}: {fe}"
            if t == f"{g} ({f})":
                return f"{ge} ({fe})"
    if " vs " in t:
        a, b = (norm(x) for x in t.split(" ", 1)[1].split(" vs "))
        if a in GROUP_EN and b in GROUP_EN:
            return f"{t.split(' ', 1)[0]} {GROUP_EN[a]} vs {GROUP_EN[b]}"
    raise SystemExit(f"no English translation for: {t!r}")


def fonts(run, size):
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    run.font.size = Pt(size)
    szcs = OxmlElement("w:szCs")
    szcs.set(qn("w:val"), str(int(size * 2)))
    rpr.append(szcs)


def write(par, text, size=9, bold=False, italic=False, grey=False):
    run = par.add_run(text)
    run.bold, run.italic = bold or None, italic or None
    if grey:
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    fonts(run, size)


def para(doc, text, size=10, bold=False, italic=False, before=0, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(before), Pt(after)
    if bold:
        p.paragraph_format.keep_with_next = True
    write(p, text, size, bold, italic)
    return p


def table(doc, header, rows, widths, size=9):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.autofit = False
    for i, h in enumerate(header):
        t.rows[0].cells[i].text = ""
        write(t.rows[0].cells[i].paragraphs[0], h, size, bold=True)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ""
            lines = v if isinstance(v, list) else [v]
            for j, line in enumerate(lines):
                p = cells[i].paragraphs[0] if j == 0 else cells[i].add_paragraph()
                write(p, line, size)
    hdr = OxmlElement("w:tblHeader")
    hdr.set(qn("w:val"), "true")
    t.rows[0]._tr.get_or_add_trPr().append(hdr)
    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Cm(widths[i])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def two_col(doc, lines):
    """Thai text and its translation, one row per line of the form."""
    table(doc, ["Thai (original)", "English translation"], [[norm(x), en(x)] for x in lines if norm(x)], [8.5, 8.5])


def options(field):
    return "; ".join(f"{norm(o)} ({en(o)})" for o in field["options"])


def fmt(item):
    req = all(f.get("required") for f in item.get("fields", [])) if item.get("fields") else False
    base = TYPE_EN[item["type"]] + (" (required)" if req else " (optional)")
    if item["type"] in ("choice", "checkbox"):
        return [base + ":", options(item["fields"][0])]
    return base


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    form = json.loads(FORM.read_text(encoding="utf-8"))
    items = form["items"]
    sections, current = [], {"head": None, "items": []}
    for it in items:
        if it["type"] == "section":
            sections.append(current)
            current = {"head": it, "items": []}
        else:
            current["items"].append(it)
    sections.append(current)
    intro, s1, s2, s3, s4 = sections
    if len(sections) != 5 or len(intro["items"]) != 1:
        raise SystemExit("unexpected form structure")

    if EXPORT.exists():  # the export's headings must be the form's items, in order
        cols = [norm(c) for c in pd.read_excel(EXPORT, sheet_name=0, nrows=0).columns]
        expect = [norm(intro["items"][0]["title"])] + [norm(i["title"]) for i in s1["items"]]
        level, seen = 0, {}
        for it in s2["items"]:
            if it["type"] == "text":
                level += 1
                continue
            t = norm(it["title"])
            expect.append(t if level == 1 else f"{t} {level}")
        for it in s3["items"]:
            expect += [f"{norm(it['title'])} [{norm(f['row_label'])}]" for f in it["fields"]]
        expect += [norm(i["title"]) for i in s4["items"]]
        got = cols[1:]
        bad = [(a, b) for a, b in zip(expect, got) if a != b]
        if len(expect) != len(got) or bad:
            raise SystemExit(f"export headings differ from the form: {len(expect)} vs {len(got)}; first: {bad[:2]}")
        print(f"the {len(got)} item columns of the response export match the form")

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.0))
    props = doc.core_properties
    props.author = props.last_modified_by = props.comments = props.keywords = ""
    props.title = "Questionnaire S1"

    para(doc, "Questionnaire S1. Survey of teachers on the importance of seven groups of student factors", 13, bold=True)
    para(doc, "Supplementary material to: Reweighting or Augmenting? Two Routes for Bringing Teacher Knowledge into Data "
              "for Predicting Mathematics Achievement. Data", 9, italic=True)
    para(doc, "The survey was administered in Thai as a Google Form between 29 October and 5 November 2026. This document "
              "reproduces the form in full: its title and introduction, the heading and instructions of each section, every "
              "item, and every response option, in the original Thai followed by an English translation. Grade 6 (ป.6) "
              "is the sixth year of Thai primary school, and Grade 5 (ป.5) the fifth.", 10)

    para(doc, "Title and introduction of the form", 11, bold=True, before=8)
    two_col(doc, [form["form_title"]] + form["form_description"].split("\n"))

    para(doc, "Consent", 11, bold=True, before=8)
    c = intro["items"][0]
    table(doc, ["Item", "Thai (original)", "English translation", "Response format"],
          [["Consent", norm(c["title"]), en(c["title"]), fmt(c)]], [1.6, 5.4, 5.2, 4.8])

    for s, label in ((s1, "Section 1"), (s4, "Section 4")):
        if s is s4:
            continue
        para(doc, f"{en(s['head']['title'])}. {en(s['head']['description'])}", 11, bold=True, before=8)
        two_col(doc, [s["head"]["title"], s["head"]["description"]])
        table(doc, ["Item", "Thai (original)", "English translation", "Response format"],
              [[norm(i["title"]).split(" ", 1)[0], norm(i["title"]), en(i["title"]), fmt(i)] for i in s["items"]],
              [1.2, 5.6, 5.4, 4.8])

    para(doc, en(s2["head"]["title"]), 11, bold=True, before=8)
    two_col(doc, [s2["head"]["title"]] + s2["head"]["description"].split("\n"))
    levels = [i for i in s2["items"] if i["type"] == "text"]
    fields = []
    for it in s2["items"]:
        if it["type"] == "text":
            fields.append([])
        else:
            fields[-1].append(it)
    if any([norm(f["title"]) for f in fs] != [norm(f["title"]) for f in fields[0]] for fs in fields):
        raise SystemExit("the seven fields differ between levels")
    para(doc, "Each level of thinking was introduced by its heading and description, followed by the same seven "
              "short-answer fields, one per factor group, in the order shown below; every field required an answer, "
              "and the form did not check that the points summed to 100.", 10)
    table(doc, ["Level (Thai)", "Description (Thai)", "Level and description (English)"],
          [[norm(lv["title"]), norm(lv["description"]), [en(lv["title"]), en(lv["description"])]] for lv in levels],
          [3.4, 6.6, 7.0])
    table(doc, ["Order", "Field (Thai, original)", "English translation", "Response format"],
          [[str(j + 1), norm(f["title"]), en(f["title"]), fmt(f)] for j, f in enumerate(fields[0])], [1.3, 6.0, 6.2, 3.5])

    para(doc, en(s3["head"]["title"]), 11, bold=True, before=8)
    two_col(doc, [s3["head"]["title"]] + s3["head"]["description"].split("\n"))
    cols3 = s3["items"][0]["fields"][0]["options"]
    if any(f["options"] != cols3 for it in s3["items"] for f in it["fields"]):
        raise SystemExit("the grids of section 3 do not share one set of columns")
    para(doc, "Each pair was presented as a grid with one row for each group of the pair and the columns "
              f"{', '.join(cols3)}; an answer was required in both rows.", 10)
    table(doc, ["Item", "Pair (Thai, original)", "English translation", "Response format"],
          [[norm(i["title"]).split(" ", 1)[0], norm(i["title"]).split(" ", 1)[1], en(i["title"]).split(" ", 1)[1], fmt(i)]
           for i in s3["items"]], [1.2, 6.2, 6.4, 3.2])

    para(doc, f"{en(s4['head']['title'])}. {en(s4['head']['description']).split('.')[0]}", 11, bold=True, before=8)
    two_col(doc, [s4["head"]["title"], s4["head"]["description"]])
    table(doc, ["Item", "Thai (original)", "English translation", "Response format"],
          [[norm(i["title"]).split(" ", 1)[0], norm(i["title"]), en(i["title"]), fmt(i)] for i in s4["items"]],
          [1.2, 5.6, 5.4, 4.8])

    doc.save(OUT)
    n = 1 + len(s1["items"]) + sum(len(f) for f in fields) + len(s3["items"]) + len(s4["items"])
    print(f"wrote {OUT.name}: consent, {len(s1['items'])} items in section 1, {len(levels)} levels x {len(fields[0])} "
          f"fields in section 2, {len(s3['items'])} pairs in section 3, {len(s4['items'])} items in section 4 "
          f"({n} items in all, every Thai text translated)")


if __name__ == "__main__":
    main()
