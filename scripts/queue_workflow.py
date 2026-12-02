"""Queue selection and isolated persistence. Job success is not a trusted FAP receipt."""
import hashlib,json,os,sys
from pathlib import Path
from build_queue import reconcile,batch,save
STATE=Path("config/build-queue.json")
def policy(receipt):
    h=hashlib.sha256()
    h.update(json.dumps(json.loads(Path(receipt).read_text()),sort_keys=True).encode())
    for root in ("scripts","translator","models","memory","dictionary","config",".github/workflows"):
        for p in sorted(Path(root).rglob("*")):
            if p.is_file() and p!=STATE and "__pycache__" not in p.parts and p.suffix!=".pyc":
                h.update(json.dumps([str(p),hashlib.sha256(p.read_bytes()).hexdigest()]).encode())
    h.update(b"ufbt-0.2.6 ubuntu-24.04")
    return h.hexdigest()
def main():
    action,*args=sys.argv[1:]
    if action=="verify":
        if policy(args[0])!=args[1]:raise SystemExit("Queue policy mismatch")
    elif action=="select":
        catalog,receipt,limit=args
        key=policy(receipt)
        state=reconcile(json.loads(Path(catalog).read_text()),json.loads(STATE.read_text()),key)
        request=os.environ.get("REQUEST_ID","")
        if request:
            from request_identity import identity as request_identity
            matches=[k for k in state["active"] if request_identity(state["entries"][k]["app"],json.loads(Path(receipt).read_text())["sdk_sha256"])==request]
            if len(matches)!=1:raise ValueError("Request not uniquely present in eligible catalog")
            k=matches[0]
            rows=[dict(state["entries"][k]["app"],queue_id=k)]
        else:
            rows=batch(state,int(limit))
        save(STATE,state);save(Path("selected.json"),rows)
        with open(os.environ["GITHUB_OUTPUT"],"a") as out:
            print("policy="+key,file=out)
            print("count="+str(len(rows)),file=out)
            print("matrix="+json.dumps({"include":[dict(r,slot=i) for i,r in enumerate(rows)]},separators=(",",":")),file=out)
    elif action=="persist":
        folder,jobs,expected,run=args
        folder=Path(folder)
        selected=json.loads((folder/"selected.json").read_text())
        snapshot=json.loads((folder/"config/build-queue.json").read_text())
        current=json.loads(STATE.read_text())
        # Preserve concurrent edits; only merge newly discovered keys.
        for k,v in snapshot["entries"].items():current["entries"].setdefault(k,v)
        current["active"]=snapshot["active"]
        by_name={j["name"]:j for j in map(json.loads,Path(jobs).read_text().splitlines())}
        for app in selected:
            k=app["queue_id"];row=current["entries"][k]
            if row["policy"]!=expected:raise ValueError("Policy mismatch")
            job=by_name.get("trial-"+k)
            if not job or job.get("conclusion") not in {"success","failure"}:continue
            if row.get("status")!="pending":continue
            receipt={"run_id":int(run),"job_id":job["id"],"conclusion":job["conclusion"]}
            if row.get("receipt")==receipt:continue
            row.update(status="trial_job_passed" if job["conclusion"]=="success" else "failed",attempts=row["attempts"]+1,receipt=receipt,publication_allowed=False)
        save(STATE,current)
    else:raise ValueError("Unknown action")
if __name__=="__main__":main()
