"""Build a single translated app with the released DONNY BOY SDK."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import shutil
from porting import repair
from validate_abi import inspect
from compatibility_cache import lookup
from ufbt_setup import normalize
from extra_catalog import external_apps
import urllib.request

ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--compatibility-cache",type=Path)
    p.add_argument("--source-revision")
    p.add_argument("--source-app")
    a = p.parse_args()
    source, output = a.source.resolve(), a.output.resolve()
    config = json.loads((ROOT / "config/sdk.json").read_text())
    manifests = list(source.rglob("application.fam"))
    if len(manifests) != 1:
        raise SystemExit("Expected exactly one application.fam")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise SystemExit("Symlinks not supported")
    app = manifests[0].parent
    if not list(external_apps(manifests[0].read_text())):
        raise SystemExit('Not an external FAP application')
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
        if a.source_revision and a.source_app:
            evidence=lookup(a.compatibility_cache,sha,a.source_revision,a.source_app)
            (output.parent/"compatibility-advisory.json").write_text(json.dumps(evidence,indent=2))
        env = {k:v for k,v in os.environ.items() if k in {"PATH","HOME","LANG","LC_ALL","TMPDIR","SYSTEMROOT"}}
        env["UFBT_HOME"] = str(Path(temp) / "ufbt")
        init = subprocess.run(["ufbt","update","--hw-target",config["target"],"--local",str(sdk)],cwd=temp,env=env,capture_output=True,text=True,errors="replace",timeout=300)
        (output.parent / "ufbt-init.log").write_text(init.stdout+init.stderr)
        print(init.stdout+init.stderr)
        init.check_returncode()
        (output.parent / 'sdk-normalization.json').write_text(json.dumps(normalize(env['UFBT_HOME']),indent=2))
        if (app / "dist").exists():
            raise SystemExit("Pre-existing dist directory not allowed")
        policy = json.loads((ROOT / "config/porting.json").read_text())
        history = []
        report = output.parent / "porting-report.json"
        for attempt in range(min(3, max(0, int(policy["max_attempts"]))) + 1):
            result = subprocess.run(["ufbt"],cwd=app,env=env,stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT,text=True,errors="replace",timeout=1200)
            print(result.stdout)
            report.write_text(json.dumps({"attempt":attempt+1,"returncode":result.returncode,
                                         "changes":history,"status":"built" if result.returncode==0 else "failed",
                                         "publication_allowed":False},indent=2))
            if result.returncode == 0:
                break
            if attempt >= min(3, max(0, int(policy["max_attempts"]))) or not repair(app,result.stdout,sha,history):
                raise SystemExit("Build failed; no approved porting rule available")
            if (app / "dist").is_symlink():
                raise SystemExit("Unexpected dist symlink")
            if (app / "dist").exists():
                shutil.rmtree(app / "dist")
        artifacts = list((app / "dist").glob("*.fap"))
        if len(artifacts) != 1 or artifacts[0].is_symlink():
            raise SystemExit("Expected exactly one generated FAP")
        fap = artifacts[0]
        data = fap.read_bytes()
        preflight = inspect(data)
        (output / "abi-preflight.json").write_text(json.dumps(preflight,indent=2))
        (output / fap.name).write_bytes(data)
        (output / "build.json").write_text(json.dumps({"firmware":config["firmware"],"target":config["target"],"sdk_sha256":sha,"file":fap.name,"sha256":hashlib.sha256(data).hexdigest()},indent=2))

if __name__ == "__main__":
    main()
