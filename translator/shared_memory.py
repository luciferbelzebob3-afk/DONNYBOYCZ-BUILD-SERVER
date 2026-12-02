"""Reuse firmware translations only for matching UI function and argument."""
import json,re
from pathlib import Path
from model import validate
from coverage import UI_ARGS
ROOT=Path(__file__).resolve().parents[1]
LITERAL=re.compile(r'"(?:\\.|[^"\\\n])*"')
def slot(context):
    if context.count("<TEXT>")!=1:return None
    prefix=context.split("<TEXT>",1)[0]
    m=re.search(r'\b([A-Za-z_]\w*)\s*\(([^();{}]*)$',prefix)
    if not m:return None
    fn,arg=m.group(1),m.group(2).count(",")
    if UI_ARGS.get(fn,-99)==arg or (fn=="dialog_message_set_buttons" and arg in (1,2,3)):
        return fn,arg
    return None
class FirmwareMemory:
    def __init__(self,root=ROOT):
        self.index={}
        meta=json.loads((root/"memory/firmware-index.json").read_text())
        count=0
        for path in meta["files"]:
            for row in json.loads((root/path).read_text()):
                count+=1
                source,target=row["source"],row["translation"]
                if not all(LITERAL.fullmatch(v) for v in (source,target)):continue
                position=slot(row["context"])
                if position is not None:
                    self.index.setdefault((source[1:-1],*position),set()).add(target[1:-1])
        if count!=meta["entries"]:raise ValueError("Incomplete firmware memory")
    def lookup(self,row):
        if row.get("decision")!="ui" or row.get("reason")!="ast_direct_ui_argument":return None
        choices=self.index.get((row["source"],row.get("call"),row.get("argument")),set())
        if len(choices)!=1:return None
        value=next(iter(choices))
        try:
            if validate(row["source"],value,row.get("max_chars",max(len(row["source"]),16)))!=value:return None
        except ValueError:return None
        return value
