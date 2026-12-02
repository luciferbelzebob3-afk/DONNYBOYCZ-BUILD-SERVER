"""Automatic conservative UI translation; uncertain candidates block release."""
import argparse
import json
import re
from pathlib import Path
from pipeline import extract, apply
from dual_model import propose
from pixel_validation import attach
import subprocess,os
from coverage import classify, summarize
from model import TOKEN, glossary_lookup
from translation_memory import Memory
from shared_memory import FirmwareMemory
ROOT = Path(__file__).resolve().parents[1]

# Only direct literal arguments in known UI APIs. Other literals are not
# silently classified as non-UI: they require future coverage rules.
UI = re.compile(r'\b(?:dialog_message_set_text|dialog_message_set_header|widget_add_string_element|widget_add_string_multiline_element|canvas_draw_str|canvas_draw_str_aligned|submenu_add_item|variable_item_list_add|text_input_set_header_text|popup_set_header|popup_set_text)\s*\([^;{}"]*$', re.S)
NON_UI = re.compile(r'^\s*#\s*include\s*$', re.M)

def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("report", type=Path)
    p.add_argument("--trial", action="store_true", help="Compile partial translations for diagnostics only")
    p.add_argument('--font-metrics',type=Path)
    p.add_argument('--layout-budgets',type=Path)
    a = p.parse_args(argv)
    if bool(a.font_metrics)!=bool(a.layout_budgets):p.error('Both pixel inputs are required')
    rows = extract(a.source)
    classify(a.source, rows)
    # Exact reviewed format strings only; preserve all conversion tokens.
    for row in rows:
        if row["reason"]=="formatted_text_needs_dataflow" and row["source"] in {"%u m (new best)","Best: %u m, Tot: $%u"} and row["path"]=="jetpack.c":
            row.update(decision="ui",reason="reviewed_jetpack_format")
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
    if a.font_metrics:attach(rows,a.font_metrics,a.layout_budgets)
    def prepare_repair():
        if os.environ.get("DONNY_LAZY_QWEN")=="1":
            subprocess.run(["bash",str(ROOT/"models/start-qwen.sh")],check=True,cwd=ROOT)
    propose(rows,prepare_repair=prepare_repair)
    for row in rows:
        if row["decision"] == "ui":
            candidate = row.get("candidate","")
            row["approved"] = bool(row.get("review") in {"agreement","validated"} and
                                   candidate and candidate.isascii() and all(32<=ord(c)<127 for c in candidate) and
                                   row.get("pixel_validation",{}).get("status")!="overflow" and
                                   (candidate.strip().casefold() != row["source"].strip().casefold() or row.get("origin") == "glossary") and
                                   TOKEN.findall(candidate) == TOKEN.findall(row["source"]) and
                                   len(candidate) <= row.get("max_chars", max(len(row["source"]), 16)))
    for row in rows:
        if row.get("origin") not in {"marian","qwen_repair"}:
            memory.record(row)
    memory.save()
    summary = summarize(a.source, rows)
    summary["model_counts"] = {name:sum(r.get("origin")==name for r in rows) for name in ("glossary","firmware_memory","memory","marian","qwen_repair")}
    summary["repair_queue"] = sum("marian_error" in r for r in rows)
    summary["semantic_review_verified"] = False
    summary["pixel_status"] = {s:sum(r.get("pixel_validation",{}).get("status","unknown_layout")==s for r in rows if r["decision"]=="ui") for s in ("fits","overflow","unknown_layout","unknown_dynamic_width","unknown_escape")}
    summary["full_pixel_coverage_verified"] = False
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
