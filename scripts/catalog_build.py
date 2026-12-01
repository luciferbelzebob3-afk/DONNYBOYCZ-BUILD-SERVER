"""Prepare one pinned app and verify a cached or newly built FAP."""
import argparse,hashlib,json,re,shutil,subprocess
from pathlib import Path
from extra_catalog import external_apps
from validate_api import load
from validate_fap import check
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare(root,subdir,revision,dest):
    if not re.fullmatch(r"[0-9a-f]{40}",revision):raise ValueError("Invalid revision")
    if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=revision:raise ValueError("Revision mismatch")
    app=(root/subdir).resolve()
    if not app.is_relative_to(root.resolve()) or not (app/"application.fam").is_file():raise ValueError("Missing app manifest")
    if not list(external_apps((app/"application.fam").read_text())):raise ValueError("Not external FAP")
    if any(p.is_symlink() for p in app.rglob("*")):raise ValueError("Symlink in source")
    shutil.copytree(app,dest,ignore=shutil.ignore_patterns(".git","dist",".ufbt","build"))
def verify(output,sdk):
    meta=json.loads((output/"build.json").read_text())
    receipt=json.loads((sdk/"verified.json").read_text())
    if meta["sdk_sha256"]!=receipt["sdk_sha256"] or meta["firmware"]!=receipt["firmware"] or meta["target"]!="f7":raise ValueError("SDK mismatch")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.fap",meta["file"]):raise ValueError("Invalid FAP name")
    fap=output/meta["file"]
    if fap.is_symlink() or sha(fap)!=meta["sha256"]:raise ValueError("FAP checksum mismatch")
    csvs=list((sdk/"headers").rglob("api_symbols.csv"))
    if len(csvs)!=1:raise ValueError("Expected one API inventory")
    api,exports=load(csvs[0])
    report=check(fap.read_bytes(),exports,api)
    (output/"fap-validation.json").write_text(json.dumps(report,indent=2))
def fingerprint(root):
    h=hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_symlink():raise ValueError("Symlink in input")
        if p.is_file():
            h.update(json.dumps([p.relative_to(root).as_posix(),sha(p)],separators=(",",":")).encode())
    return h.hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage",choices=["prepare","verify","fingerprint"])
    p.add_argument("paths",nargs="+")
    a=p.parse_args()
    if a.stage=="prepare":
        root,subdir,revision,dest=a.paths;prepare(Path(root),subdir,revision,Path(dest))
    elif a.stage=="verify":verify(*map(Path,a.paths))
    else:print(fingerprint(Path(a.paths[0])))
if __name__=="__main__":main()
