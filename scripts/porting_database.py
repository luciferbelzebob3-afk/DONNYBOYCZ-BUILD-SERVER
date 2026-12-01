"""Populate pending candidates and stage reviewed rules without auto-activation."""
import argparse
import json
from pathlib import Path
import re

def main():
    p=argparse.ArgumentParser()
    p.add_argument("analysis",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=json.loads(a.analysis.read_text())
    sha=report["sdk_sha256"]
    if not re.fullmatch("[a-f0-9]{64}",sha): raise ValueError("Invalid SDK hash")
    candidates={}
    for c in report["candidates"]:
        key=(c["old_header"],c["new_header"],c["source"])
        candidates[key]={**c,"sdk_sha256":sha,"status":"needs_review","activation_allowed":False}
    a.output.write_text(json.dumps({"sdk_sha256":sha,"candidates":list(candidates.values()),"activation_allowed":False},indent=2))
if __name__=="__main__":
    main()
