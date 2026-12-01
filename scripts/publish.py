"""Prepare immutable release metadata; do not publish unverified binaries."""
import hashlib,json,re,sys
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
# The current build artifact cannot establish trusted provenance, ABI,
# translation coverage or license compliance. Never grant write access here.
raise SystemExit("Publication blocked: trusted validation and license bundle required")
