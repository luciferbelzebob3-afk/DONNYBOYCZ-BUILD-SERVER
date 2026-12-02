"""Prepare and publish digest-bound, independently reviewed release bundles."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
from distribution_catalog import generate,REPO
def digest(p):
    if p.is_symlink() or not p.is_file():raise ValueError("Invalid asset")
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def prepare(root,meta,approval,report):
    row=approval["distribution"]
    if any(row[k]!=meta[k] for k in ("sha256","sdk_sha256","firmware","target")):raise ValueError("Distribution identity mismatch")
    if row["api_version"]!=report["api_version"]:raise ValueError("API mismatch")
    tag="fap-"+meta["sha256"]
    url=f"https://github.com/{REPO}/releases/download/{tag}/{meta['file']}"
    if row["download_url"]!=url:raise ValueError("Release URL mismatch")
    bundle=root/"source-license.zip"
    if digest(bundle)!=approval.get("source_bundle_sha256"):raise ValueError("Source/license bundle mismatch")
    prospective=dict(approval,release_verified=True,release_reference=tag)
    generate([row],{meta["sha256"]:prospective})
    (root/"release-plan.json").write_text(json.dumps({"tag":tag,"row":row,"file":meta["file"],"bundle_sha256":digest(bundle)},indent=2))
def gh(*args):
    return subprocess.check_output(["gh",*args],text=True)
def publish(root):
    if os.environ.get("GITHUB_REF")!="refs/heads/main":raise ValueError("Production release requires main")
    plan=json.loads((root/"release-plan.json").read_text())
    row=plan["row"];tag=plan["tag"]
    if tag!="fap-"+row["sha256"] or not re.fullmatch(r"[A-Za-z0-9_.-]+\.fap",plan["file"]):raise ValueError("Invalid plan")
    fap=root/plan["file"];bundle=root/"source-license.zip"
    approvals_path=Path("config/publication-approvals.json")
    approvals=json.loads(approvals_path.read_text());a=approvals[row["sha256"]]
    if a["distribution"]!=row or digest(fap)!=row["sha256"] or digest(bundle)!=a["source_bundle_sha256"]:raise ValueError("Asset or approval changed")
    prospective=dict(a,release_verified=True,release_reference=tag)
    approvals[row["sha256"]]=prospective
    registry=Path("config/distribution-releases.json")
    rows=json.loads(registry.read_text())
    rows=[r for r in rows if (r["id"],r["sdk_sha256"])!=(row["id"],row["sdk_sha256"])]+[row]
    catalog=generate(rows,approvals)
    # Never overwrite existing assets. Existing release must match exact digests.
    try:
        release=json.loads(gh("release","view",tag,"--repo",REPO,"--json","assets,isDraft"))
    except subprocess.CalledProcessError:
        gh("release","create",tag,str(fap),str(bundle),"--repo",REPO,"--target",os.environ["GITHUB_SHA"],"--title",tag,"--notes","Reviewed DONNY BOY FAP","--draft")
        release=json.loads(gh("release","view",tag,"--repo",REPO,"--json","assets,isDraft"))
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        gh("release","download",tag,"--repo",REPO,"--dir",tmp,"--pattern",plan["file"],"--pattern","source-license.zip")
        if digest(Path(tmp)/plan["file"])!=row["sha256"] or digest(Path(tmp)/"source-license.zip")!=a["source_bundle_sha256"]:raise ValueError("Remote asset mismatch")
    if release["isDraft"]:gh("release","edit",tag,"--repo",REPO,"--draft=false")
    for path,data in ((approvals_path,approvals),(registry,rows),(Path("distribution/catalog.json"),catalog)):
        path.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":publish(Path(sys.argv[1]))
