"""Conservative automatic porting of reviewed SDK include migrations."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r"[A-Za-z0-9_./-]+\.h")
MISSING = re.compile(r"fatal error:\s*([A-Za-z0-9_./-]+\.h):\s*No such file or directory")

def repair(app, log, sdk_hash, history):
    policy = json.loads((ROOT / "config/porting.json").read_text())
    missing = set(MISSING.findall(log))
    for rule in policy["rules"]:
        old, new = rule["old_header"], rule["new_header"]
        if rule.get("sdk_sha256") != sdk_hash or not rule.get("review_reference"):
            continue
        if old not in missing or not all(HEADER.fullmatch(x) and ".." not in Path(x).parts and not x.startswith("/") for x in (old,new)):
            continue
        if old == new:
            continue
        pattern = re.compile(rb'(?m)^([ \t]*#[ \t]*include[ \t]*)([<"])'+re.escape(old.encode())+rb'([>"])([ \t]*(?://[^\r\n]*)?\r?)$')
        for path in sorted(app.rglob("*")):
            if path.is_symlink() or not path.is_file() or path.suffix not in {".c",".h",".cpp",".hpp",".cc"}:
                continue
            if any(part in {"dist",".git","build",".ufbt"} for part in path.relative_to(app).parts):
                continue
            data = path.read_bytes()
            updated = pattern.sub(lambda m: m[1]+m[2]+new.encode()+m[3]+m[4] if (m[2],m[3]) in {(b"<",b">"),(b'"',b'"')} else m[0], data)
            if updated != data:
                history.append({"file":str(path.relative_to(app)), "old":old,"new":new,
                                "before":hashlib.sha256(data).hexdigest(),"after":hashlib.sha256(updated).hexdigest(),
                                "review_reference":rule["review_reference"]})
                path.write_bytes(updated)
                return True
    return False
