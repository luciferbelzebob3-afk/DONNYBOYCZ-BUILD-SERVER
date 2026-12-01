"""Automatic conservative UI translation; uncertain candidates block release."""
import argparse
import json
import re
from pathlib import Path
from pipeline import extract, propose, apply
from coverage import classify, summarize
from model import TOKEN, glossary_lookup
from translation_memory import Memory
from shared_memory import FirmwareMemory
ROOT = Path(__file__).resolve().parents[1]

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
    classify(a.source, rows)
    from syntax_analysis import analyze
    syntax = analyze(a.source, rows)
    a.report.with_name(a.report.stem + '-syntax.json').write_text(json.dumps(syntax,indent=2))
    for row in rows:
        if row["decision"] == "ui":
            value = glossary_lookup(row["source"],row.get("max_chars",max(len(row["source"]),16)))
            if value is not None:
                row.update(candidate=value, second_candidate=value, review="agreement", origin="glossary")
    firmware = FirmwareMemory(ROOT)
    for row in rows:
        if row["decision"] == "ui" and "candidate" not in row:
            value=firmware.lookup(row)
            if value is not None:
                row.update(candidate=value,second_candidate=value,review="agreement",origin="firmware_memory")
    memory = Memory(a.report.with_name("translation-memory.json"), ROOT)
    for row in rows:
        if row["decision"] == "ui" and "candidate" not in row:
            memory.restore(row)
    propose([r for r in rows if "candidate" not in r])
    for row in rows:
        if row["decision"] == "ui":
            candidate = row.get("candidate","")
            row["approved"] = bool(row.get("review") == "agreement" and
                                   candidate and candidate.isascii() and
                                   (candidate.strip().casefold() != row["source"].strip().casefold() or row.get("origin") == "glossary") and
                                   TOKEN.findall(candidate) == TOKEN.findall(row["source"]) and
                                   len(candidate) <= row.get("max_chars", max(len(row["source"]), 16)))
    for row in rows:
        memory.record(row)
    memory.save()
    summary = summarize(a.source, rows)
    if syntax['parse_errors'] or syntax['unmatched_literals']:
        summary['candidate_coverage_complete'] = False
    summary['syntax_parse_errors'] = syntax['parse_errors']
    summary['syntax_unmatched_literals'] = syntax['unmatched_literals']
    a.report.with_name(a.report.stem + "-coverage.json").write_text(json.dumps(summary,indent=2))
    a.report.write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    if a.trial:
        # Preserve unresolved literals; original report remains the coverage evidence.
        trial_rows = [dict(r) if r["decision"] == "ui" and r.get("approved") else dict(r, decision="non_ui") for r in rows]
        apply(a.source, trial_rows)
        return
    if not any(r["decision"] == "ui" for r in rows):
        raise SystemExit("No recognized UI candidates; coverage not established")
    if not summary["candidate_coverage_complete"]:
        raise SystemExit("Uncertain candidates: translation blocked")
    apply(a.source, rows)

if __name__ == "__main__":
    main()
