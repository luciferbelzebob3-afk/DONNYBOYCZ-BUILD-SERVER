"""Strict reference benchmark; never treats successful inference as translation quality."""
import argparse,json
from pathlib import Path
from model import translate,TOKEN
ROOT=Path(__file__).resolve().parents[1]
def evaluate(case,fn=translate):
    results=[]
    for _ in range(2):
        try:
            v=fn(case["source"],case["context"],case["max_chars"])
            results.append({"text":v,"valid":v in case["accepted"] and v.isascii() and len(v)<=case["max_chars"] and TOKEN.findall(v)==TOKEN.findall(case["source"]) and v.casefold()!=case["source"].casefold()})
        except Exception as e:
            results.append({"valid":False,"error":str(e)})
    return {"source":case["source"],"accepted":case["accepted"],"attempts":results,"passed":all(x["valid"] for x in results) and results[0].get("text")==results[1].get("text")}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);p.add_argument("--offset",type=int,default=0);p.add_argument("--limit",type=int,default=0);a=p.parse_args()
    cases=json.loads((ROOT/"tests/fixtures/translation-quality.json").read_text())
    if a.offset<0 or a.limit<0:raise ValueError("Invalid range")
    cases=cases[a.offset:a.offset+a.limit if a.limit else None]
    if not cases:raise ValueError("Empty benchmark")
    rows=[evaluate(c) for c in cases]
    passed=sum(r["passed"] for r in rows)
    report={"offset":a.offset,"passed":passed,"total":len(rows),"accuracy":passed/len(rows),"cases":rows}
    a.output.write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
    if passed!=len(rows):raise SystemExit(1)
if __name__=="__main__":main()
