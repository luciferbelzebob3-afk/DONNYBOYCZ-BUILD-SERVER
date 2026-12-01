"""Independent SDK smoke test before any third-party code."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
from ufbt_setup import normalize
from validate_api import load
from validate_fap import check
from sdk_compiler import settings
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--sdk",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    sdk=a.sdk.resolve();out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    report={}
    def save(): (out/"reference-report.json").write_text(json.dumps(report,indent=2))
    def run(name,args,cwd,env):
        result=subprocess.run(args,cwd=cwd,env=env,capture_output=True,text=True,errors="replace",timeout=600)
        (out/(name+".log")).write_text(result.stdout+result.stderr)
        result.check_returncode()
        return result.stdout+result.stderr
    try:
        receipt=json.loads((sdk/"verified.json").read_text())
        sha=hashlib.sha256((sdk/"sdk.zip").read_bytes()).hexdigest()
        if sha!=receipt["sdk_sha256"]:raise ValueError("SDK receipt mismatch")
        csvs=list((sdk/"headers").rglob("api_symbols.csv"))
        if len(csvs)!=1:raise ValueError("Expected one API inventory")
        api,exports=load(csvs[0])
        flags,compiler=settings(sdk/"headers")
        report["sdk_health"]={"status":"passed","sha256":sha,"api":api,"compiler_probe":compiler,"flags":flags}
        save()
        env={k:v for k,v in os.environ.items() if k in {"PATH","HOME","LANG","LC_ALL"}}
        env["UFBT_HOME"]=str(out/"state")
        run("init",["ufbt","update","--hw-target","f7","--local",str(sdk/"sdk.zip")],out,env)
        report["normalization"]=normalize(env["UFBT_HOME"])
        app=out/"app";shutil.copytree(ROOT/"tests/fixtures/reference",app)
        run("build",["ufbt"],app,env)
        faps=list((app/"dist").glob("*.fap"))
        if len(faps)!=1:raise ValueError("Expected one reference FAP")
        data=faps[0].read_bytes()
        report["reference_build"]={"status":"passed","sha256":hashlib.sha256(data).hexdigest()}
        save()
        report["reference_validation"]=check(data,exports,api)
        report["status"]="passed"
    except Exception as e:
        report["status"]="failed";report["error"]=str(e);raise
    finally:save()
if __name__=="__main__":main()
