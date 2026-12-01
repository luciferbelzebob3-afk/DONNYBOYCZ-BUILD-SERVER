"""Build a single translated app with the released DONNY BOY SDK."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    source, output = a.source.resolve(), a.output.resolve()
    config = json.loads((ROOT / "config/sdk.json").read_text())
    manifests = list(source.rglob("application.fam"))
    if len(manifests) != 1:
        raise SystemExit("Expected exactly one application.fam")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise SystemExit("Symlinks not supported")
    app = manifests[0].parent
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise SystemExit("Output directory must be empty")
    with tempfile.TemporaryDirectory() as temp:
        sdk = Path(temp) / config["sdk_url"].rsplit("/", 1)[-1]
        with urllib.request.urlopen(config["checksums_url"], timeout=60) as response:
            sums = response.read().decode()
        matches = [line.split()[0] for line in sums.splitlines()
                   if len(line.split()) >= 2 and line.split()[-1].lstrip("*").rsplit("/",1)[-1] == sdk.name]
        if len(matches) != 1 or not re.fullmatch(r"[a-fA-F0-9]{64}", matches[0]):
            raise SystemExit("SDK checksum missing or ambiguous")
        with urllib.request.urlopen(config["sdk_url"], timeout=120) as response:
            sdk.write_bytes(response.read())
        sha = hashlib.sha256(sdk.read_bytes()).hexdigest()
        if sha != matches[0].lower():
            raise SystemExit("SDK checksum mismatch")
        env = {k:v for k,v in os.environ.items() if k in {"PATH","HOME","LANG","LC_ALL","TMPDIR","SYSTEMROOT"}}
        env["UFBT_HOME"] = str(Path(temp) / "ufbt")
        subprocess.run(["ufbt","update","--local",str(sdk)],cwd=temp,env=env,check=True)
        if (app / "dist").exists():
            raise SystemExit("Pre-existing dist directory not allowed")
        subprocess.run(["ufbt"],cwd=app,env=env,check=True,timeout=1200)
        artifacts = list((app / "dist").glob("*.fap"))
        if len(artifacts) != 1 or artifacts[0].is_symlink():
            raise SystemExit("Expected exactly one generated FAP")
        fap = artifacts[0]
        data = fap.read_bytes()
        if not data.startswith(b"\x7fELF"):
            raise SystemExit("Invalid ELF header")
        (output / fap.name).write_bytes(data)
        (output / "build.json").write_text(json.dumps({"firmware":config["firmware"],"target":config["target"],"sdk_sha256":sha,"file":fap.name,"sha256":hashlib.sha256(data).hexdigest()},indent=2))

if __name__ == "__main__":
    main()
