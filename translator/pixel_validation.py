"""Only reviewed layout budgets; unknown geometry is never certified."""
import hashlib,json
from pathlib import Path
from font_metrics import REV,width
from model import TOKEN
def attach(rows,metrics_path,layout_path):
    metrics=json.loads(Path(metrics_path).read_text())
    layout=json.loads(Path(layout_path).read_text())
    if metrics["firmware_revision"]!=REV or layout["firmware_revision"]!=REV:
        raise ValueError("Font/layout revision mismatch")
    if layout["metrics_sha256"]!=hashlib.sha256(Path(metrics_path).read_bytes()).hexdigest():
        raise ValueError("Layout metrics hash mismatch")
    index={}
    for item in layout["entries"]:
        key=(item["path"],item["start"],item["source"],item["source_sha256"])
        if key in index:raise ValueError("Duplicate layout entry")
        if not item.get("review_reference") or type(item["max_pixels"]) is not int or not 1<=item["max_pixels"]<=128:
            raise ValueError("Invalid reviewed layout budget")
        index[key]=item
    for row in rows:
        item=index.get((row["path"],row["start"],row["source"],row["hash"]))
        if row["decision"]=="ui" and item:
            row["pixel_budget"]={"font":item["font"],"max_pixels":item["max_pixels"],"glyphs":metrics["fonts"][item["font"]]}
def measure(row,value):
    budget=row.get("pixel_budget")
    if not budget:return {"status":"unknown_layout"}
    # Dynamic substitutions have unknown runtime widths. Only literal percent and newline are supported.
    if any(t not in (r"\n",) for t in TOKEN.findall(value)):
        return {"status":"unknown_dynamic_width"}
    if "\\" in value.replace(r"\n",""):
        return {"status":"unknown_escape"}
    try:
        pixels=max(width(line,budget["glyphs"]) for line in value.split(r"\n"))
    except KeyError as exc:
        raise ValueError("Missing font glyph: "+str(exc)) from exc
    return {"status":"fits" if pixels<=budget["max_pixels"] else "overflow","pixels":pixels,"limit":budget["max_pixels"]}
def check_pixels(row,value):
    result=measure(row,value)
    row["pixel_validation"]=result
    if result["status"]=="overflow":
        raise ValueError(f'Pixel overflow: {result["pixels"]} px > {result["limit"]} px')
    return value
def repair_hint(row):
    budget=row.get("pixel_budget")
    if not budget:return ""
    return f'\nUse a shorter natural Czech UI label, maximum {budget["max_pixels"]} pixels in {budget["font"]}. Preserve meaning and all placeholders. Never truncate words mechanically.'
