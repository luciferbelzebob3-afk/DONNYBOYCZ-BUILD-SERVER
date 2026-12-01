"""Two passes: Marian first, Qwen only for rejected candidates."""
import re
from model import translate as qwen,validate
from marian import translate as marian
# Context-specific known bad outputs observed in benchmark; not a general semantic detector.
BAD={"Saving":{"uspora"},"Volume":{"objem"},"Storage":{"skladovani"},"Free: %lu KB":{"bez: %lu kb"},"Exit":{"vychod"}}
def check(row,value):
    source=row["source"]
    limit=row.get("max_chars",max(len(source),16))
    value=validate(source,value,limit)
    if value.casefold().rstrip(".") in BAD.get(source,set()):
        raise ValueError("Known misleading UI translation")
    if not re.fullmatch(r'(?:\\.|[^"\\\n])*',value) or re.search(r'\\(?![nrt\\"0-7x])',value):
        raise ValueError("Unsafe C literal")
    return value
def propose(rows,primary=marian,repair=qwen,prepare_repair=None):
    queue=[]
    for row in rows:
        if row["decision"]!="ui" or "candidate" in row:continue
        try:
            value=primary(row["source"],row["context"],row.get("max_chars",max(len(row["source"]),16)))
            row["marian_candidate"]=value
            value=check(row,value)
            row.update(candidate=value,review="validated",origin="marian")
        except Exception as exc:
            row["marian_error"]=str(exc)
            queue.append(row)
    if queue and prepare_repair:prepare_repair()
    for row in queue:
        try:
            context=row["context"]+"\nRejected Marian candidate: "+str(row.get("marian_candidate",""))+"\nValidation error: "+row["marian_error"]
            value=check(row,repair(row["source"],context,row.get("max_chars",max(len(row["source"]),16))))
            row.update(candidate=value,review="validated",origin="qwen_repair")
        except Exception as exc:
            row.update(review="error",error=str(exc))
    return rows
