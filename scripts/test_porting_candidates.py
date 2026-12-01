"""Compile header probes against the verified SDK; never auto-approve app changes."""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
from sdk_compiler import settings

def main():
    p=argparse.ArgumentParser()
    p.add_argument("sdk",type=Path)
    p.add_argument("candidates",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    receipt=json.loads((a.sdk/"verified.json").read_text())
    sha=hashlib.sha256((a.sdk/"sdk.zip").read_bytes()).hexdigest()
    db=json.loads(a.candidates.read_text())
    if sha!=receipt["sdk_sha256"] or sha!=db["sdk_sha256"]:
        raise ValueError("SDK hash mismatch")
    root=(a.sdk/"headers").resolve()
    flags,version=settings(root)
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        probe=Path(tmp)/"probe.c"
        for c in db["candidates"]:
            old=c["old_header"]
            path=(root/c["new_header"]).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError("Invalid candidate path")
            if hashlib.sha256(path.read_bytes()).hexdigest()!=c["header_sha256"]:
                raise ValueError("Header hash mismatch")
            parts=Path(c["new_header"]).parts
            if "f7_sdk" not in parts: raise ValueError("Unknown SDK layout")
            new="/".join(parts[parts.index("f7_sdk")+1:])
            if old==new: continue
            row={**c,"normalized_header":new,"activation_allowed":False}
            for label,header in (("old",old),("new",new)):
                if any(x in header for x in ('"',"\n","\r","<",">")): raise ValueError("Invalid include")
                probe.write_text("#include <"+header+">\nint probe(void){return 0;}\n")
                result=subprocess.run(["arm-none-eabi-gcc",*flags,"-c",str(probe),"-o",str(Path(tmp)/"probe.o")],capture_output=True,text=True,timeout=60)
                row[label+"_compiles"]=result.returncode==0
                row[label+"_diagnostics"]=result.stderr[-4000:]
            row["status"]="header_probe_passed" if row["new_compiles"] and not row["old_compiles"] else "needs_review"
            results.append(row)
    a.output.write_text(json.dumps({"sdk_sha256":sha,"compiler":version,"flags":flags,"results":results,"activation_allowed":False},indent=2))
if __name__=="__main__":
    main()
