"""Compare public SDK CSV signatures; never assert binary compatibility."""
import argparse
import csv
import json
from pathlib import Path

def load(path):
    with path.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not {"entry","status","name","type","params"} <= set(reader.fieldnames or []):
            raise ValueError("Unexpected API CSV schema")
        rows=list(reader)
    versions=[r["name"] for r in rows if r["entry"]=="Version" and r["status"]=="+"]
    if len(versions)!=1:
        raise ValueError("Expected one active API version")
    symbols={}
    for r in rows:
        if r["status"]!="+" or r["entry"] not in {"Function","Variable"}:
            continue
        if r["name"] in symbols:
            raise ValueError("Duplicate export "+r["name"])
        symbols[r["name"]]=[r["entry"],r["type"],r["params"]]
    if not symbols:
        raise ValueError("Empty export inventory")
    return versions[0],symbols

def compare(target,source):
    return {"missing":sorted(source.keys()-target.keys()),
            "changed":[{"name":n,"source":source[n],"target":target[n]} for n in sorted(source.keys() & target.keys()) if source[n]!=target[n]],
            "matching_signatures":sorted(n for n in source.keys() & target.keys() if source[n]==target[n]),
            "abi_verified":False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sdk",type=Path,required=True)
    p.add_argument("--source",nargs=2,action="append",required=True)
    p.add_argument("--output",type=Path,default=Path("api-analysis.json"))
    a=p.parse_args()
    candidates=sorted(a.sdk.rglob("api_symbols.csv"))
    if len(candidates)!=1:
        raise SystemExit("SDK must contain exactly one api_symbols.csv")
    version,target=load(candidates[0])
    report={"target_api":version,"comparisons":[],"publication_allowed":False}
    for name,path in a.source:
        v,s=load(Path(path))
        report["comparisons"].append({"source":name,"source_api":v,**compare(target,s)})
    a.output.write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":
    main()
