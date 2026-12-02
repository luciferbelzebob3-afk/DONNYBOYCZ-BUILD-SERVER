"""Prepare immutable release metadata; do not publish unverified binaries."""
import hashlib,json,re,sys
from validate_fap import check
from validate_api import load
from pathlib import Path

root=Path(sys.argv[1])
meta=json.loads((root/"build.json").read_text())
name=meta["file"]
if not re.fullmatch(r"[A-Za-z0-9_.-]+\.fap",name):
    raise SystemExit("Invalid FAP filename")
fap=root/name
if fap.is_symlink() or hashlib.sha256(fap.read_bytes()).hexdigest()!=meta["sha256"]:
    raise SystemExit("FAP checksum mismatch")
sdk=json.loads(Path("config/sdk.json").read_text())
if meta["firmware"]!=sdk["firmware"] or meta["target"]!=sdk["target"]:
    raise SystemExit("SDK mismatch")
verified=Path("work/sdk")
receipt=json.loads((verified/"verified.json").read_text())
if receipt["sdk_sha256"]!=meta["sdk_sha256"] or receipt["firmware"]!=meta["firmware"]:
    raise SystemExit("Verified SDK mismatch")
csvs=list((verified/"headers").rglob("api_symbols.csv"))
if len(csvs)!=1:
    raise SystemExit("SDK API inventory missing or ambiguous")
version,exports=load(csvs[0])
report=check(fap.read_bytes(),exports,version)
(root/"fap-validation.json").write_text(json.dumps(report,indent=2))
from publication_gate import review
registry=json.loads(Path("config/publication-approvals.json").read_text())
gate=review(meta,report,registry)
(root/"publication-gate.json").write_text(json.dumps(gate,indent=2))
print(json.dumps(gate))
# The current build artifact cannot establish trusted provenance, ABI,
# translation coverage or license compliance. Never grant write access here.
raise SystemExit("Publication blocked: trusted validation and license bundle required")
