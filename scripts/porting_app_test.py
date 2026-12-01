"""App-scoped evidence; never promote a header-only probe to a global rule."""
import argparse,hashlib,json,re,shutil,subprocess,tempfile,os
from pathlib import Path
from validate_fap import check
from validate_api import load
ROOT=Path(__file__).resolve().parents[1]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sdk",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    db=json.loads((ROOT/"config/porting-candidates.json").read_text())
    sha=digest(a.sdk/"sdk.zip")
    if sha!=db["sdk_sha256"]: raise ValueError("SDK changed")
    api,exports=load(next((a.sdk/"headers").rglob("api_symbols.csv")))
    a.output.mkdir(parents=True,exist_ok=True)
    results=[]
    for c in db["candidates"]:
        source=ROOT/"sources"/c["source"]
        old=c["old_header"]
        header=source/old
        row={**c,"status":"blocked","activation_allowed":False}
        results.append(row)
        app=next((x for x in header.parents if x.is_relative_to(source) and (x/"application.fam").is_file()),None)
        if app is None or not header.is_file():
            row["reason"]="No standalone application manifest or header";continue
        row["revision"]=subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()
        row["app"]=app.relative_to(source).as_posix()
        # A repo path is not automatically an include spelling.
        pattern=re.compile(rb'(?m)^([ \t]*#[ \t]*include[ \t]*)([<"])'+re.escape(old.encode())+rb'([>"])')
        paths=[x for x in app.rglob("*") if x.is_file() and not x.is_symlink() and x.suffix in {".c",".h",".cpp",".hpp",".cc"}]
        refs=[x.relative_to(app).as_posix() for x in paths if pattern.search(x.read_bytes())]
        row["dependencies"]=refs
        if not refs:
            row["reason"]="No exact include reference; local header is not a migration rule";continue
        if any(x.is_symlink() for x in app.rglob("*")):
            row["reason"]="Symlink in app";continue
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp); env={k:v for k,v in os.environ.items() if k in {"PATH","HOME","LANG","LC_ALL"}}
            env["UFBT_HOME"]=str(t/"ufbt")
            sdk=t/"sdk.zip";shutil.copyfile(a.sdk/"sdk.zip",sdk)
            try:
                subprocess.run(["ufbt","update","--local",str(sdk)],cwd=t,env=env,check=True,timeout=300)
                def build(label):
                    dest=t/label;shutil.copytree(app,dest)
                    if label=="patched":
                        for ref in refs:
                            f=dest/ref
                            f.write_bytes(pattern.sub(lambda m:m[1]+m[2]+c["new_header"].encode()+m[3],f.read_bytes()))
                    result=subprocess.run(["ufbt"],cwd=dest,env=env,capture_output=True,text=True,errors="replace",timeout=600)
                    log=result.stdout+result.stderr
                    row[label+"_log"]=log[-12000:]
                    return result.returncode,dest,log
                rc,_,log=build("baseline")
                if rc==0 or not re.search(r"fatal error:\s*"+re.escape(old)+r":\s*No such file",log):
                    row["reason"]="Baseline does not demonstrate missing include";continue
                rc,dest,_=build("patched")
                if rc: row["reason"]="Patched build failed";continue
                faps=list((dest/"dist").glob("*.fap"))
                if len(faps)!=1: raise ValueError("Expected one FAP")
                row["validation"]=check(faps[0].read_bytes(),exports,api)
                row["fap_sha256"]=digest(faps[0])
                row["status"]="app_build_verified"
                row["reason"]="Requires semantic and ABI review before activation"
            except (ValueError,KeyError,OSError,subprocess.SubprocessError) as e:
                row["reason"]=str(e)
    (a.output/"app-evidence.json").write_text(json.dumps(results,indent=2))
    cache={}
    for row in results:
        key=hashlib.sha256(json.dumps([sha,row["source"],row.get("revision"),row.get("app"),row["old_header"],row["new_header"]],separators=(",",":")).encode()).hexdigest()
        cache[key]=row
    (a.output/"compatibility-cache.json").write_text(json.dumps(cache,indent=2))
    (a.output/"activation-queue.json").write_text(json.dumps([r for r in results if r["status"]=="app_build_verified"],indent=2))
if __name__=="__main__":main()
