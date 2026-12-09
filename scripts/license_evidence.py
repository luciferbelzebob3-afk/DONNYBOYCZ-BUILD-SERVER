"""Collect pinned source license evidence; never infer dependency licensing."""
import hashlib,json,os,sys
from pathlib import Path
from agent_checks import license_check

LICENSE_NAMES=("license","licence","copying","notice","copyright","third_party_licenses","third-party-licenses")
def is_license_file(path):
    name=path.name.lower()
    return name.startswith(LICENSE_NAMES) or name in {"authors","patents"}

def main():
    root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2])
    repo=os.environ["SOURCE_REPO"];revision=os.environ["SOURCE_SHA"]
    result={"schema_version":2,"repository":repo,"revision":revision,
            "publication_allowed":False,"files":[],"repository_license":{},
            "dependency_review":"pending","asset_review":"pending"}
    try:
        result["repository_license"]=license_check({"repository":repo,"sha":revision})
    except Exception as exc:
        result["repository_license"]={"status":"blocked","error":str(exc)}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.is_file() or ".git" in p.relative_to(root).parts:continue
        if is_license_file(p) and p.stat().st_size<=2*1024*1024:
            data=p.read_bytes()
            result["files"].append({"path":p.relative_to(root).as_posix(),
                "sha256":hashlib.sha256(data).hexdigest(),"size":len(data)})
    result["license_file_count"]=len(result["files"])
    result["license_file_status"]="found" if result["files"] else "missing"
    result["notice_paths"]=[x["path"] for x in result["files"]]
    result["limitations"]=[
        "Repository SPDX metadata identifies the repository license, not necessarily every file or bundled asset.",
        "A license file is evidence of text presence, not proof that all source files are covered by it.",
        "Dependency and asset licensing require separate review; neither is inferred from repository metadata."
    ]
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":main()
