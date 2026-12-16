"""Extract the structure of a public Google Form from its saved view page into JSON.

usage: python -I extract_form.py <form.html> <out.json>

Google Forms embeds every section, item, description, option and grid row of the form in the page as
FB_PUBLIC_LOAD_DATA_, including the sections that a respondent only sees after the first page. Used on
7 Dec 2026 to read the teacher survey (https://forms.gle/9VkEa78xYNyBrucf7) into survey_form.json, from
which make_questionnaire_s1.py builds Questionnaire S1. Reads only the page; submits nothing.
"""
import json, re, sys
from pathlib import Path
html = Path(sys.argv[1]).read_text(encoding="utf-8")
m = re.search(r"FB_PUBLIC_LOAD_DATA_\s*=\s*(\[.*?\]);\s*</script>", html, re.S)
data = json.loads(m.group(1))
TYPES = {0: "short", 1: "paragraph", 2: "choice", 3: "dropdown", 4: "checkbox", 5: "scale", 6: "text", 7: "grid",
         8: "section", 9: "date", 10: "time", 11: "image", 12: "video"}
out = {"file_title": data[3], "form_title": data[1][8], "form_description": data[1][0], "items": []}
for it in data[1][1]:
    item = {"id": it[0], "title": it[1], "description": it[2], "type": TYPES.get(it[3], it[3])}
    if len(it) > 4 and it[4]:
        rows = []
        for e in it[4]:
            opts = [o[0] for o in (e[1] or [])] if len(e) > 1 else []
            row = {"options": opts, "required": bool(e[2]) if len(e) > 2 else None}
            if len(e) > 3 and e[3]:
                row["row_label"] = e[3][0] if isinstance(e[3], list) else e[3]
            if len(e) > 6 and e[6]:
                row["scale_labels"] = e[6]
            rows.append(row)
        item["fields"] = rows
    out["items"].append(item)
Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("title:", out["form_title"] or out["file_title"], "| items:", len(out["items"]))
from collections import Counter
print(Counter(i["type"] for i in out["items"]))
