"""Download and verify the configured SDK, then extract without unsafe paths."""
import hashlib
import json
import re
import stat
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
import argparse

ROOT = Path(__file__).resolve().parents[1]
def main():
    p = argparse.ArgumentParser()
    p.add_argument("output", type=Path)
    a = p.parse_args()
    cfg = json.loads((ROOT / "config/sdk.json").read_text())
    a.output.mkdir(parents=True, exist_ok=True)
    if any(a.output.iterdir()):
        p.error("Output must be empty")
    name = cfg["sdk_url"].rsplit("/",1)[-1]
    with urllib.request.urlopen(cfg["checksums_url"],timeout=60) as response:
        sums = response.read(1024*1024).decode()
    matches = [s.split()[0] for s in sums.splitlines() if len(s.split())>=2 and s.split()[-1].lstrip("*").rsplit("/",1)[-1]==name]
    if len(matches)!=1 or not re.fullmatch(r"[a-fA-F0-9]{64}",matches[0]):
        raise SystemExit("Missing or ambiguous checksum")
    archive = a.output / "sdk.zip"
    cache = Path.home()/".cache/donny-sdk"/(matches[0].lower()+".zip")
    data = cache.read_bytes() if cache.is_file() and cache.stat().st_size<=256*1024*1024 else b""
    if hashlib.sha256(data).hexdigest()!=matches[0].lower():
        with urllib.request.urlopen(cfg["sdk_url"],timeout=120) as response:
            data = response.read(256*1024*1024+1)
    if len(data)>256*1024*1024 or hashlib.sha256(data).hexdigest()!=matches[0].lower():
        raise SystemExit("SDK size or checksum mismatch")
    cache.parent.mkdir(parents=True,exist_ok=True)
    cache.write_bytes(data)
    archive.write_bytes(data)
    with zipfile.ZipFile(archive) as z:
        seen=set()
        if sum(i.file_size for i in z.infolist())>1024*1024*1024:
            raise SystemExit("SDK expanded size limit")
        for i in z.infolist():
            path=PurePosixPath(i.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in i.filename or ":" in i.filename or stat.S_ISLNK(i.external_attr>>16) or str(path) in seen:
                raise SystemExit("Unsafe SDK archive")
            seen.add(str(path))
        z.extractall(a.output/"headers")
    (a.output/"verified.json").write_text(json.dumps({"firmware":cfg["firmware"],"sdk_sha256":matches[0].lower()},indent=2))
if __name__=="__main__":
    main()
