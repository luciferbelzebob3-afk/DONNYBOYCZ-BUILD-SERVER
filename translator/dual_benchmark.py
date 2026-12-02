"""Measure real routing, not oracle-assisted repair."""
import argparse,json,subprocess,time
from pathlib import Path
from dual_model import propose
from marian import translate as marian
from model import translate as qwen
ROOT=Path(__file__).resolve().parents[1]
def run(cases,primary=marian,repair=qwen,prepare=None):
    rows=[dict(source=c["source"],context=c["context"],max_chars=c["max_chars"],decision="ui") for c in cases]
    calls=[]
    def wrap(name,fn):
        def call(s,c,l):
            calls.append((name,s))
            return fn(s,c,l)
        return call
    start=time.monotonic()
    propose(rows,wrap("marian",primary),wrap("qwen",repair),prepare)
    queue=[r["source"] for r in rows if "marian_error" in r]
    actual=[s for name,s in calls if name=="qwen"]
    routing=actual==queue and calls==[("marian",c["source"]) for c in cases]+[("qwen",s) for s in queue]
    for r,c in zip(rows,cases):
        r["reference_match"]=r.get("candidate") in c["accepted"]
        r["marian_reference_match"]=r.get("marian_candidate") in c["accepted"]
        r["accepted"]=c["accepted"]
    total=len(rows)
    return dict(total=total,routing_verified=routing,qwen_calls=len(actual),qwen_calls_avoided=total-len(actual),repair_queue=len(queue),repaired=sum(r.get("origin")=="qwen_repair" and r["reference_match"] for r in rows),missed_errors=sum(r.get("origin")=="marian" and not r["reference_match"] for r in rows),unresolved=sum("candidate" not in r for r in rows),marian_passed=sum(r["marian_reference_match"] for r in rows),passed=sum(r["reference_match"] for r in rows),elapsed_seconds=round(time.monotonic()-start,2),cases=rows)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--limit",type=int,default=0)
    a=p.parse_args()
    cases=json.loads((ROOT/"tests/fixtures/translation-quality.json").read_text())
    if a.limit<0:raise ValueError("Invalid limit")
    report=run(cases[:a.limit or None],prepare=lambda:subprocess.run(["bash","models/start-qwen.sh"],cwd=ROOT,check=True))
    a.output.write_text(json.dumps(report,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="cases"},indent=2))
    if not report["routing_verified"] or report["passed"]!=report["total"]:raise SystemExit(1)
if __name__=="__main__":main()
