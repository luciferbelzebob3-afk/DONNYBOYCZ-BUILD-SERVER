"""Collect source license evidence; never infer dependency licensing."""
import hashlib,json,os,sys
from pathlib import Path
from agent_checks import license_check
def main():
    root=Path(sys.argv[1]);out=Path(sys.argv[2])
    repo=os.environ["SOURCE_REPO"];revision=os.environ["SOURCE_SHA"]
    result={"repository":repo,"revision":revision,"publication_allowed":False,"files":[]}
    try:
        result["repository_license"]=license_check({"repository":repo,"sha":revision})
    except Exception as exc:
        result["repository_license"]={"status":"blocked","error":str(exc)}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not p.is_file() or ".git" in p.relative_to(root).parts:continue
        if p.name.lower().startswith(("license","licence","copying","notice","copyright")) and p.stat().st_size<=1024*1024:
            result["files"].append({"path":p.relative_to(root).as_posix(),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
    result["dependency_review"]="pending"
    out.write_text(json.dumps(result,indent=2))
if __name__=="__main__":main()
