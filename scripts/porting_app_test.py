"""App-scoped evidence; never promote a header-only probe to a global rule."""
import argparse,hashlib,json,re,shutil,subprocess,tempfile,os
from pathlib import Path
from validate_fap import check
from validate_api import load
from dependency_resolver import graph, INCLUDE
from sdk_compiler import settings
from ufbt_setup import normalize
from extra_catalog import external_apps
ROOT=Path(__file__).resolve().parents[1]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sdk",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--source",choices=["unleashed","momentum","roguemaster"])
    a=p.parse_args()
    db=json.loads((ROOT/"config/porting-candidates.json").read_text())
    sha=digest(a.sdk/"sdk.zip")
    if sha!=db["sdk_sha256"]: raise ValueError("SDK changed")
    api,exports=load(next((a.sdk/"headers").rglob("api_symbols.csv")))
    a.output.mkdir(parents=True,exist_ok=True)
    results=[]
    init_env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','LANG','LC_ALL'}}
    init_env['UFBT_HOME']=str((a.output/'ufbt-state').resolve())
    init_env["FBT_TOOLCHAIN_PATH"]=str((a.output/"shared-toolchain").resolve())
    init=subprocess.run(['ufbt','update','--hw-target','f7','--local',str((a.sdk/'sdk.zip').resolve())],env=init_env,capture_output=True,text=True,errors='replace',timeout=300)
    (a.output/'ufbt-init.log').write_text(init.stdout+init.stderr)
    if init.returncode:
        print(init.stdout+init.stderr)
        raise SystemExit(init.returncode)
    (a.output/"sdk-normalization.json").write_text(json.dumps(normalize(init_env["UFBT_HOME"]),indent=2))
    for c in db["candidates"]:
        if a.source and c["source"]!=a.source:continue
        source=ROOT/"sources"/c["source"]
        old=c["old_header"]
        header=source/old
        row={**c,"sdk_sha256":sha,"status":"blocked","activation_allowed":False}
        results.append(row)
        app=next((x for x in header.parents if x.is_relative_to(source) and (x/"application.fam").is_file()),None)
        if app is None or not header.is_file():
            row["reason"]="No standalone application manifest or header";continue
        row["revision"]=subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()
        row["app"]=app.relative_to(source).as_posix()
        try:
            if not list(external_apps((app/"application.fam").read_text())):
                row["status"]="not_external_fap";row["reason"]="No external application declaration";continue
        except (SyntaxError,ValueError) as e:
            row["reason"]=str(e);continue
        sdkroot=a.sdk/"headers"
        flags,_=settings(sdkroot)
        dirs=[]
        for i,flag in enumerate(flags):
            if flag in ("-I","-isystem","-iquote") and i+1<len(flags): dirs.append(flags[i+1])
            elif flag.startswith("-I") and len(flag)>2: dirs.append(flag[2:])
        dependencies=graph(app,sdkroot,dirs)
        row["dependency_graph"]=dependencies
        refs=[]
        for filename,edges in dependencies.items():
            f=Path(filename)
            if not f.is_relative_to(app.resolve()):continue
            for edge in edges:
                if edge["resolved"]==str(header.resolve()) and not edge["alternatives"]:
                    refs.append((f.relative_to(app.resolve()).as_posix(),edge["token"]))
        row["dependencies"]=refs
        if any(x.is_symlink() for x in app.rglob("*")):
            row["reason"]="Symlink in app";continue
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp); env={k:v for k,v in os.environ.items() if k in {"PATH","HOME","LANG","LC_ALL"}}
            env["UFBT_HOME"]=str(t/"ufbt")
            env["FBT_TOOLCHAIN_PATH"]=init_env["FBT_TOOLCHAIN_PATH"]
            shutil.copytree(init_env["UFBT_HOME"],env["UFBT_HOME"],symlinks=True)
            sdk=t/"sdk.zip";shutil.copyfile(a.sdk/"sdk.zip",sdk)
            try:
                def build(label):
                    dest=t/label;shutil.copytree(app,dest)
                    if label=="patched":
                        for ref,token in refs:
                            if token not in missing:continue
                            f=dest/ref
                            f.write_bytes(INCLUDE.sub(lambda m:m[1]+m[2]+c["new_header"].encode()+m[4] if m[3].decode("utf-8",errors="replace")==token else m[0],f.read_bytes()))
                    result=subprocess.run(["ufbt"],cwd=dest,env=env,capture_output=True,text=True,errors="replace",timeout=600)
                    log=result.stdout+result.stderr
                    row[label+"_log"]=log[-12000:]
                    return result.returncode,dest,log
                rc,dest,log=build("baseline")
                status="baseline_compatible"
                if rc:
                    missing=set(re.findall(r"fatal error:\s*([^\r\n:]+):\s*No such file",log))
                    if not any(token in missing for _,token in refs):
                        row["reason"]="Baseline failed without a proven candidate include";continue
                    rc,dest,_=build("patched")
                    if rc: row["reason"]="Patched build failed";continue
                    status="app_build_verified"
                faps=list((dest/"dist").glob("*.fap"))
                if len(faps)!=1: raise ValueError("Expected one FAP")
                row["validation"]=check(faps[0].read_bytes(),exports,api)
                row["fap_sha256"]=digest(faps[0])
                row["status"]=status
                row["reason"]="Static FAP validation passed; runtime ABI not verified"
            except (ValueError,KeyError,OSError,subprocess.SubprocessError) as e:
                row["reason"]=str(e)
    (a.output/"app-evidence.json").write_text(json.dumps(results,indent=2))
    cache={}
    for row in results:
        key=hashlib.sha256(json.dumps([sha,row["source"],row.get("revision"),row.get("app"),row["old_header"],row["new_header"]],separators=(",",":")).encode()).hexdigest()
        cache[key]=row
    (a.output/"compatibility-cache.json").write_text(json.dumps(cache,indent=2))
    (a.output/"activation-queue.json").write_text(json.dumps([r for r in results if r["status"]=="app_build_verified"],indent=2))
    if not any(r["status"] in {"baseline_compatible","app_build_verified"} for r in results):
        raise SystemExit("No application passed build and FAP validation")
if __name__=="__main__":main()
