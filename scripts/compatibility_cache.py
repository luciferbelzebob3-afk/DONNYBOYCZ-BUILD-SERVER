"""Read app evidence as advisory metadata only, never bypass validation."""
import json
from pathlib import Path
def lookup(path,sdk_sha,revision,app):
    if not path or not Path(path).is_file():return []
    data=json.loads(Path(path).read_text())
    return [{"status":r["status"],"fap_sha256":r.get("fap_sha256")} for r in data.values()
            if r.get("sdk_sha256")==sdk_sha and r.get("revision")==revision and r.get("app")==app]
