"""Persistent firmware evidence and explicitly promoted app proposals."""
import json,re
from pathlib import Path
from model import validate,TOKEN
ROOT=Path(__file__).resolve().parents[1]
# Restrict cross-app reuse to simple, recognizable display calls.
SINK=re.compile(r'\b(?:popup_set_header|popup_set_text|dialog_message_set_header|dialog_message_set_text|canvas_draw_str|canvas_draw_str_aligned|text_input_set_header_text|submenu_add_item|widget_add_string_element|widget_add_string_multiline_element)\s*\([^();{}]*$')
def sink(context):
    m=SINK.search(context)
    return m.group().split("(")[0].strip() if m else None
class FirmwareMemory:
    def __init__(self,root=ROOT):
        self.index={}
        meta=json.loads((root/"memory/firmware-index.json").read_text())
        count=0
        for path in meta["files"]:
            for row in json.loads((root/path).read_text()):
                count+=1
                source,target=row["source"],row["translation"]
                if not all(re.fullmatch(r'"(?:\\.|[^"\\\n])*"',v) for v in (source,target)):continue
                key=(source[1:-1],sink(row["context"].split("<TEXT>",1)[0]))
                if key[1]:self.index.setdefault(key,set()).add(target[1:-1])
        if count!=meta["entries"]:raise ValueError("Incomplete firmware memory")
    def lookup(self,row):
        if row.get("decision")!="ui":return None
        # The lexical context contains the source literal; use its exact location.
        context=row["context"]
        prefix=context[:min(row["start"],120)]
        name=sink(prefix)
        choices=self.index.get((row["source"],name),set())
        if len(choices)!=1:return None
        value=next(iter(choices))
        try:
            if validate(row["source"],value,row.get("max_chars",max(len(row["source"]),16)))!=value:return None
        except ValueError:return None
        return value
