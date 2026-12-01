"""Deterministic bounded selection of pinned external catalog candidates."""
import argparse,json,re
from pathlib import Path
def select(data,limit=None):
    groups={}
    for row in data["applications"]:
        if not re.fullmatch(r"[a-f0-9]{40}",row.get("sha","")):continue
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",row.get("repository","")):continue
        path=Path(row.get("subdir","."))
        if path.is_absolute() or ".." in path.parts:continue
        groups.setdefault(row.get("source","unknown"),[]).append(row)
    return [dict(row,selection_status="pending_checkout_and_manifest_validation")
            for source in sorted(groups)
            for row in sorted(groups[source],key=lambda r:(r["repository"],r["sha"],r["subdir"]))[:limit]]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("catalog",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--per-source",type=int,default=0)
    a=p.parse_args()
    if a.per_source<0:p.error("Invalid limit")
    a.output.write_text(json.dumps(select(json.loads(a.catalog.read_text()),a.per_source or None),indent=2))
if __name__=="__main__":main()
