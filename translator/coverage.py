"""Conservative source coverage: lexical evidence, not full C data flow."""
import re
from collections import Counter
from pathlib import Path
UI_ARGS={
"submenu_add_item_ex":1,"submenu_change_item_label":2,"submenu_set_header":1,
"variable_item_set_item_label":1,"variable_item_set_locked":2,"button_menu_set_header":1,"number_input_set_header_text":1,
"submenu_add_lockable_item":1,
"dialog_ex_set_header":1,"dialog_ex_set_text":1,"dialog_ex_set_left_button_text":1,"dialog_ex_set_right_button_text":1,"dialog_ex_set_center_button_text":1,
"dialog_message_set_text":1,"dialog_message_set_header":1,"popup_set_header":1,
"popup_set_text":1,"canvas_draw_str":3,"canvas_draw_str_aligned":5,
"submenu_add_item":1,"variable_item_list_add":1,"variable_item_set_current_value_text":1,
"text_input_set_header_text":1,"byte_input_set_header_text":1,"widget_add_string_element":6,
"widget_add_string_multiline_element":6,"widget_add_text_box_element":7,
"widget_add_button_element":2,"button_menu_add_item":1,"button_panel_add_label":4,
"elements_button_left":1,"elements_button_right":1,"elements_button_center":1,
"elements_multiline_text":3,"elements_multiline_text_aligned":5,
"text_box_set_text":1,"text_box_set_focus":-1,"loading_set_text":1,
"widget_add_text_scroll_element":5,"elements_button_up":1,"elements_button_down":1,
"elements_progress_bar_with_text":5,"elements_multiline_text_framed":3,"elements_bubble_str":3,
"elements_scrollable_text_line_str":4,"elements_text_box":7,"dialog_message_set_buttons":-2,"file_browser_set_ext":-1,
"notification_message":-1,"furi_string_set_str":-1}
def is_ui_argument(fn,arg):
    return arg>=0 and (UI_ARGS.get(fn)==arg or (fn=="dialog_message_set_buttons" and arg in (1,2,3)) or (fn=="submenu_add_lockable_item" and arg==6))
LEX=re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|[A-Za-z_]\w*|[(),;{}=]')
def contexts(text):
    stack=[];prev="";out={}
    for m in LEX.finditer(text):
        t=m.group()
        if t.startswith(("//","/*")):continue
        if t=="(":stack.append([prev,0])
        elif t==")":
            if stack:stack.pop()
        elif t=="," and stack:stack[-1][1]+=1
        elif t.startswith('"'):out[m.start()]=tuple(stack[-1]) if stack else ("",-1)
        prev=t
    return out
def classify(root,rows):
    grouped={}
    for row in rows:grouped.setdefault(row["path"],[]).append(row)
    for name,group in grouped.items():
        text=(root/name).read_bytes().decode("utf-8")
        ctx=contexts(text)
        for row in group:
            pos=row["start"];prefix=text[max(0,pos-400):pos]
            line=prefix.rsplit("\n",1)[-1]
            fn,arg=ctx.get(pos,("",-1))
            row.update(decision="pending",reason="unresolved_literal",call=fn,argument=arg)
            if re.fullmatch(r"\s*#\s*include\s*",line):
                row.update(decision="non_ui",reason="include_path")
            elif fn in UI_ARGS and is_ui_argument(fn,arg):
                row.update(decision="ui",reason="direct_ui_argument")
            elif Path(name).suffix==".fam" and fn=="App" and re.search(r"\bname\s*=\s*$",prefix):
                row.update(decision="ui",reason="manifest_display_name",max_chars=31)
            elif Path(name).suffix==".fam" and fn=="App" and re.search(r"\b(?:appid|entry_point|fap_icon|fap_icon_assets|fap_category|fap_author|fap_weburl|fap_version|requires|provides|cdefines)\s*=\s*$",prefix):
                row.update(decision="non_ui",reason="manifest_metadata")
            elif Path(name).suffix==".fam" and fn=="App" and re.search(r"\bfap_description\s*=\s*$",prefix):
                row.update(decision="ui",reason="manifest_description",max_chars=128)
            elif re.fullmatch(r"\s*#\s*(?:error|warning)\s*",line):
                row.update(decision="non_ui",reason="compiler_diagnostic")
            elif re.search(r"\b(?:FURI_LOG_[A-Z]|furi_log_print_format)\s*\(",prefix) and fn.startswith("FURI_LOG_"):
                row.update(decision="non_ui",reason="debug_log")
            elif re.search(r"\b(?:const\s+)?char\s*(?:\*\s*)?\w+\s*(?:\[[^\]]*\])?\s*=\s*$",prefix):
                row["reason"]="string_variable_needs_dataflow"
            elif re.search(r"\b(?:snprintf|sprintf|furi_string_printf|furi_string_cat_printf)\s*\(",prefix):
                row["reason"]="formatted_text_needs_dataflow"
            elif re.search(r"\b(?:title|label|text|message|caption|description)\s*=\s*$",prefix,re.I):
                row["reason"]="possible_ui_field"
    from dataflow import resolve
    resolve(root, rows, UI_ARGS)
    return rows
def summarize(root,rows):
    counts=Counter(r["decision"] for r in rows)
    ui=[r for r in rows if r["decision"]=="ui"]
    approved=sum(bool(r.get("approved")) for r in ui)
    assets=[p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".png",".bmp",".gif",".json",".txt",".csv",".xml",".svg",".bin",".u8f"} and ".git" not in p.relative_to(root).parts]
    return {"literal_counts":dict(counts),"ui_approved":approved,"ui_total":len(ui),
            "unresolved_reasons":dict(Counter(r["reason"] for r in rows if r["decision"]=="pending")),
            "asset_review":assets,"candidate_coverage_complete":bool(ui) and approved==len(ui) and not counts["pending"] and not assets,
            "full_ui_coverage_verified":False,"publication_allowed":False}
