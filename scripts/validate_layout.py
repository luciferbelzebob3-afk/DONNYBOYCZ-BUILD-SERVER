"""Compare externally measured target-compiler layouts, not source guesses."""
import argparse
import json
from pathlib import Path

def compare(a,b):
    if a["target"]!=b["target"] or a["compiler"]!=b["compiler"] or a["flags"]!=b["flags"]:
        raise ValueError("Different compiler or target configuration")
    if not a["types"] or not b["types"]:
        raise ValueError("Empty type measurements")
    differences=[]
    for name in sorted(set(a["types"])|set(b["types"])):
        x,y=a["types"].get(name),b["types"].get(name)
        for t in (x,y):
            if t is not None and (not isinstance(t["size"],int) or t["size"]<=0 or not isinstance(t["alignment"],int) or t["alignment"]<=0 or not isinstance(t["fields"],dict)):
                raise ValueError("Invalid layout")
        if x!=y:
            differences.append({"type":name,"source":x,"target":y})
    return {"differences":differences,"matching_reported_layouts":not differences,
            "abi_verified":False,"measurement_provenance_verified":False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("target",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.write_text(json.dumps(compare(json.loads(a.source.read_text()),json.loads(a.target.read_text())),indent=2))
if __name__=="__main__":
    main()
