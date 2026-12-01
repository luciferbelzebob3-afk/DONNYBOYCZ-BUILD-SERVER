"""Stage a reviewed rule for repository review; never modify active policy."""
import argparse
import hashlib
import json
import re
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("candidate",type=Path)
    p.add_argument("evidence",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    c=json.loads(a.candidate.read_text())
    e=json.loads(a.evidence.read_text())
    for k in ("old_header","new_header","sdk_sha256"):
        if c[k]!=e[k]:
            raise SystemExit("Evidence identity mismatch")
    if not re.fullmatch("[a-f0-9]{64}",c["sdk_sha256"]):
        raise SystemExit("Invalid SDK digest")
    for k in ("old_header","new_header"):
        if not re.fullmatch(r"[A-Za-z0-9_./-]+\.h",c[k]) or c[k].startswith("/") or ".." in Path(c[k]).parts:
            raise SystemExit("Invalid header path")
    if c["old_header"]==c["new_header"]:
        raise SystemExit("No migration")
    for k in ("include_review","api_review","layout_review","build_review","semantic_review"):
        if not isinstance(e.get(k),str) or not e[k].strip():
            raise SystemExit("Missing review reference: "+k)
    result={k:c[k] for k in ("old_header","new_header","sdk_sha256")}
    result["review_reference"]=e["semantic_review"]
    result["evidence_sha256"]=hashlib.sha256(a.evidence.read_bytes()).hexdigest()
    a.output.write_text(json.dumps({"status":"pending_repository_review","activation_allowed":False,"proposed_rule":result},indent=2))
if __name__=="__main__":
    main()
