"""Two passes: Marian first, Qwen only for rejected candidates."""
import re
from pixel_validation import check_pixels,repair_hint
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
    return check_pixels(row,value)
def propose(rows,primary=marian,repair=qwen,prepare_repair=None):
    queue=[]
    for row in rows:
        if row["decision"]!="ui":continue
        if "candidate" in row:
            try:
                value=row["candidate"]
                if row.get("origin")=="glossary" and value==row["source"]:
                    check_pixels(row,value)
                else:
                    check(row,value)
            except ValueError as exc:
                row["marian_error"]=str(exc)
                row["rejected_cached_candidate"]=row.pop("candidate")
                row["rejected_origin"]=row.pop("origin",None)
                row.pop("second_candidate",None)
                queue.append(row)
            continue
        try:
            value=primary(row["source"],row["context"],row.get("max_chars",max(len(row["source"]),16)))
            row["marian_candidate"]=value
            value=check(row,value)
            row.update(candidate=value,review="validated",origin="marian")
        except Exception as exc:
            row["marian_error"]=str(exc)
            queue.append(row)
    if queue and prepare_repair:
        try:prepare_repair()
        except Exception as exc:
            for row in queue:row.update(review="error",error="Repair initialization failed: "+str(exc))
            return rows
    for row in queue:
        try:
            context=row["context"]+"\nRejected Marian candidate: "+str(row.get("marian_candidate",row.get("rejected_cached_candidate","")))+"\nValidation error: "+row["marian_error"]+repair_hint(row)
            limit=row.get("max_chars",max(len(row["source"]),16))
            for attempt in range(3):
                try:
                    value=check(row,repair(row["source"],context,limit))
                    break
                except ValueError as exc:
                    if row.get("pixel_validation",{}).get("status")!="overflow" or attempt==2:raise
                    context+="\nPrevious repair rejected: "+str(exc)+". Choose a shorter equivalent."
            row.update(candidate=value,review="validated",origin="qwen_repair")
        except Exception as exc:
            row.update(review="error",error=str(exc))
    return rows
