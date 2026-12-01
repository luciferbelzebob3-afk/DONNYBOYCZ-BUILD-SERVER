"""Automatic conservative UI translation; uncertain candidates block release."""
import argparse
import json
import re
from pathlib import Path
from pipeline import extract, propose, apply

# Only direct literal arguments in known UI APIs. Other literals are not
# silently classified as non-UI: they require future coverage rules.
UI = re.compile(r'\b(?:dialog_message_set_text|dialog_message_set_header|widget_add_string_element|widget_add_string_multiline_element|canvas_draw_str|canvas_draw_str_aligned|submenu_add_item|variable_item_list_add|text_input_set_header_text|popup_set_header|popup_set_text)\s*\([^;{}"]*$', re.S)
NON_UI = re.compile(r'^\s*#\s*include\s*$', re.M)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("report", type=Path)
    p.add_argument("--trial", action="store_true", help="Compile partial translations for diagnostics only")
    a = p.parse_args()
    rows = extract(a.source)
    for row in rows:
        text = (a.source / row["path"]).read_bytes().decode("utf-8")
        prefix = text[max(0,row["start"]-400):row["start"]]
        line = prefix.rsplit("\n",1)[-1]
        if NON_UI.fullmatch(line):
            row["decision"] = "non_ui"
        elif UI.search(prefix):
            row["decision"] = "ui"
        else:
            row["decision"] = "pending"
    propose(rows)
    for row in rows:
        if row["decision"] == "ui":
            candidate = row.get("candidate","")
            # Conservative length heuristic, not actual font measurement.
            row["approved"] = bool(row.get("review") == "agreement" and
                                   candidate != row["source"] and
                                   len(candidate) <= len(row["source"]))
    a.report.write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    if a.trial:
        # Preserve unresolved literals; original report remains the coverage evidence.
        trial_rows = [dict(r) if r["decision"] == "ui" and r.get("approved") else dict(r, decision="non_ui") for r in rows]
        apply(a.source, trial_rows)
        return
    if not any(r["decision"] == "ui" for r in rows):
        raise SystemExit("No recognized UI candidates; coverage not established")
    if any(r["decision"] == "pending" or (r["decision"] == "ui" and not r.get("approved")) for r in rows):
        raise SystemExit("Uncertain candidates: translation blocked")
    apply(a.source, rows)

if __name__ == "__main__":
    main()
