"""Bundle pinned translated source and applicable license evidence; never infer rights."""
import hashlib,json,sys,zipfile,subprocess
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(root,app,subdir,out):
    evidence=json.loads((out/"license-evidence.json").read_text())
    audit=json.loads((out/"license-audit.json").read_text())
    policy=json.loads(Path("config/owner-approval.json").read_text())
    original=(root/subdir).resolve()
    if not original.is_relative_to(root.resolve()):raise ValueError("Invalid app path")
    if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=evidence["revision"]:raise ValueError("Source revision mismatch")
    notices=[]
    for item in evidence["files"]:
        p=root/item["path"]
        if not p.resolve().is_relative_to(root.resolve()) or p.is_symlink():raise ValueError("Invalid notice")
        if p.parent==root or p.is_relative_to(original):
            if sha(p)!=item["sha256"]:raise ValueError("Notice changed")
            notices.append(p)
    local=[p for p in notices if p.is_relative_to(original)]
    blockers=list(audit.get("blockers",[]))
    if not local and "no_license_or_notice_file_inside_app_scope" not in blockers:
        blockers.append("no_app_license")
    if audit.get("publication_allowed") is not True:
        blockers.append("license_audit_not_cleared")
    report={"owner_approved":policy["owner_approval"]=="all_catalog_applications",
        "bundle_administratively_approved":policy["license_bundle_administrative_approval"],
        "repository":evidence["repository"],"revision":evidence["revision"],
        "spdx":audit.get("spdx"),"license_class":audit.get("license_class"),
        "notices":[p.relative_to(root).as_posix() for p in notices],
        "license_audit_status":audit.get("status"),"blockers":sorted(set(blockers)),
        "publication_allowed":bool(policy["owner_approval"]=="all_catalog_applications"
            and audit.get("publication_allowed") is True and not blockers)}
    bundle=out/"output/source-license.zip"
    bundle.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(bundle,"w",zipfile.ZIP_DEFLATED) as z:
        for p in sorted(app.rglob("*")):
            if p.is_symlink():raise ValueError("Source symlink")
            if p.is_file() and not set(p.relative_to(app).parts)&{".git","dist","build",".ufbt"}:z.write(p,"translated/"+p.relative_to(app).as_posix())
        for p in notices:z.write(p,"notices/"+p.relative_to(root).as_posix())
        z.write(out/"license-evidence.json","evidence/license-evidence.json")
        z.write(out/"license-audit.json","evidence/license-audit.json")
        z.writestr("provenance.json",json.dumps(report,indent=2))
    report["source_bundle_sha256"]=sha(bundle)
    (out/"license-bundle-report.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":build(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]))
