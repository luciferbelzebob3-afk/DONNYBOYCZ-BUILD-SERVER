"""Generate a deterministic catalog from independently approved releases only."""
import argparse,json,re
from pathlib import Path
from urllib.parse import urlsplit
from publication_gate import REQUIRED
REPO="luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER"
def valid(pattern,value):
    return isinstance(value,str) and re.fullmatch(pattern,value) is not None
def generate(releases,approvals):
    entries=[];seen=set()
    for row in releases:
        for key,pattern in {"id":r"[A-Za-z0-9_.-]+","repository":r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+","revision":r"[a-f0-9]{40}","sha256":r"[a-f0-9]{64}","sdk_sha256":r"[a-f0-9]{64}","api_version":r"\d+\.\d+","firmware":r"[A-Za-z0-9_.-]+","license":r"[A-Za-z0-9.+-]+"}.items():
            if not valid(pattern,row.get(key)):raise ValueError("Invalid "+key)
        if row.get("target")!="f7":raise ValueError("Invalid target")
        a=approvals.get(row["sha256"],{})
        if any(a.get(k)!=row[k] for k in ("sha256","sdk_sha256","repository","revision","api_version")):raise ValueError("Approval mismatch")
        if a.get("approval_mode")=="automatic":
            if a.get("automated_checks")!=["pinned_source","license_notice","sdk_static_validation","translation_candidates","bundle_digest"] or not a.get("run_id") or row.get("verification_level")!="automated_static":raise ValueError("Missing automated evidence")
        elif any(a.get("reviews",{}).get(k,{}).get("status")!="passed" or not a["reviews"][k].get("reference") for k in REQUIRED):raise ValueError("Missing review")
        # No trial artifacts; a separately reviewed release record is mandatory.
        if a.get("release_verified") is not True or not a.get("release_reference"):raise ValueError("Release not verified")
        if a.get("download_url")!=row.get("download_url") or a.get("license")!=row["license"]:raise ValueError("Release binding mismatch")
        u=urlsplit(row["download_url"])
        if u.scheme!="https" or u.netloc!="github.com" or u.query or u.fragment or not re.fullmatch("/"+re.escape(REPO)+r"/releases/download/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\.fap",u.path):raise ValueError("Invalid release URL")
        source="https://github.com/"+row["repository"]+"/tree/"+row["revision"]
        if row.get("source_url")!=source:raise ValueError("Source URL mismatch")
        license_url=row.get("license_url","")
        if not license_url.startswith("https://github.com/"+row["repository"]+"/blob/"+row["revision"]+"/") or any(c in license_url for c in ("..","?","#","%","\\")):raise ValueError("Invalid license URL")
        key=(row["id"],row["sdk_sha256"])
        if key in seen:raise ValueError("Duplicate app for SDK")
        seen.add(key);entries.append(dict(row))
    return {"schema_version":1,"applications":sorted(entries,key=lambda r:(r["id"],r["sdk_sha256"]))}
def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    result=generate(json.loads(Path("config/distribution-releases.json").read_text()),json.loads(Path("config/publication-approvals.json").read_text()))
    out=Path("distribution/catalog.json")
    if a.check:
        if json.loads(out.read_text())!=result:raise SystemExit("Catalog out of date")
    else:
        tmp=out.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n");tmp.replace(out)
if __name__=="__main__":main()
