"""Automatic static release policy; never asserts human or device review."""
import json,os,sys,re,hashlib
from pathlib import Path
from urllib.parse import quote
from catalog_build import verify
from release_approved import digest,prepare,publish
from distribution_catalog import REPO
from source_catalog import combined
from agent_checks import license_check

def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
def process(app,folder,sdk):
    root=folder/"output"
    meta=read(root/"build.json")
    verify(root,sdk)
    validation=read(root/"fap-validation.json")
    if not validation.get("metadata_valid"):raise ValueError("Invalid metadata")
    coverage=read(folder/"translation-report-coverage.json")
    if not coverage.get("ui_total") or coverage.get("ui_approved")!=coverage["ui_total"] or coverage.get("syntax_parse_errors") or coverage.get("syntax_unmatched_literals"):raise ValueError("Incomplete recognized UI translation")
    lic=license_check(app)
    from license_policy import publication_requirements
    audit=read(folder/"license-audit.json")
    publication_requirements(lic.get("spdx"),audit)
    evidence=read(folder/"license-bundle-report.json")
    if evidence["repository"]!=app["repository"] or evidence["revision"]!=app["sha"] or not evidence["owner_approved"]:raise ValueError("Provenance mismatch")
    if evidence.get("blockers"):raise ValueError("Unresolved license obligations: "+str(evidence["blockers"]))
    if lic.get("path") not in evidence["notices"]:raise ValueError("Missing applicable license notice")
    if app.get("subdir",".")!=".":raise ValueError("Nested app requires separate license evidence")
    bundle=root/"source-license.zip"
    if digest(bundle)!=evidence["source_bundle_sha256"]:raise ValueError("Bundle mismatch")
    import zipfile
    with zipfile.ZipFile(bundle) as z:
        notice=z.read("notices/"+lic["path"])
        if hashlib.sha1(("blob "+str(len(notice))+"\0").encode()+notice).hexdigest()!=lic["blob"]:raise ValueError("License blob mismatch")
    tag="fap-"+meta["sha256"]
    row={k:meta[k] for k in ("sha256","sdk_sha256","firmware","target")}
    row.update(id=app["id"],repository=app["repository"],revision=app["sha"],subdir=app.get("subdir","."),api_version=validation["api_version"],license=lic["spdx"],source_url="https://github.com/"+app["repository"]+"/tree/"+app["sha"],license_url="https://github.com/"+app["repository"]+"/blob/"+app["sha"]+"/"+quote(lic["path"],safe="/"),download_url=f"https://github.com/{REPO}/releases/download/{tag}/{meta['file']}",verification_level="automated_static",full_ui_coverage_verified=False,device_tested=False)
    path=Path("config/publication-approvals.json")
    approvals=read(path)
    approval=dict(row,distribution=row,source_bundle_sha256=digest(bundle),approval_mode="automatic",automated_checks=["pinned_source","license_notice","sdk_static_validation","translation_candidates","bundle_digest"],run_id=os.environ["GITHUB_RUN_ID"])
    prepare(root,meta,approval,validation)
    approvals[row["sha256"]]=approval
    write(path,approvals)
    publish(root)
def main():
    selected,trials,sdk=map(Path,sys.argv[1:])
    failures=[]
    for i,app in enumerate(read(selected)):
        try:process(app,trials/f"catalog-trial-{i}",sdk)
        except Exception as exc:
            print(f"Publication blocked for {app['id']}: {exc}")
            failures.append(app["id"])
    write(Path("distribution/install-catalog.json"),combined(read(Path("distribution/source-catalog.json")),read(Path("distribution/catalog.json"))))
    write(Path("publication-outcomes.json"), {"blocked": failures})
    print("Blocked:",failures)
if __name__=="__main__":main()
