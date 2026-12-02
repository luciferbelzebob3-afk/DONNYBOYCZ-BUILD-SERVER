"""Persistent deterministic trial queue. Never grants publication approval."""
import argparse,hashlib,json,re
from pathlib import Path
from select_catalog_tests import select

def identity(row,policy):
    return hashlib.sha256(json.dumps([row["repository"].lower(),row["sha"],row["subdir"],policy],separators=(",",":")).encode()).hexdigest()

def reconcile(catalog,previous,policy):
    if not re.fullmatch("[a-f0-9]{64}",policy):raise ValueError("Invalid policy fingerprint")
    entries=dict(previous.get("entries",{}))
    active=set()
    for row in select(catalog):
        key=identity(row,policy)
        active.add(key)
        if key not in entries:
            entries[key]={"app":row,"policy":policy,"status":"pending","attempts":0}
    return {"version":1,"entries":entries,"active":sorted(active)}

def batch(state,limit):
    if not 1<=limit<=256:raise ValueError("Invalid batch size")
    return [dict(state["entries"][k]["app"],queue_id=k) for k in state["active"] if state["entries"][k]["status"]=="pending"][:limit]

def record(state,key,result):
    row=state["entries"][key]
    if result.get("queue_id")!=key or result.get("policy")!=row["policy"]:raise ValueError("Receipt identity mismatch")
    if result.get("status") not in {"trial_passed","failed"}:raise ValueError("Invalid trial status")
    if not isinstance(result.get("run_id"),int) or result["run_id"]<=0:raise ValueError("Missing run evidence")
    if result["status"]=="trial_passed" and not re.fullmatch("[a-f0-9]{64}",result.get("fap_sha256","")):raise ValueError("Missing FAP digest")
    if row.get("receipt")==result:return
    row.update(status=result["status"],attempts=row["attempts"]+1,receipt=result,publication_allowed=False)

def save(path,data):
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    temp.replace(path)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("state",type=Path)
    sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("sync");s.add_argument("catalog",type=Path);s.add_argument("policy")
    s=sub.add_parser("batch");s.add_argument("output",type=Path);s.add_argument("--limit",type=int,default=12)
    s=sub.add_parser("record");s.add_argument("receipt",type=Path)
    s=sub.add_parser("retry");s.add_argument("key")
    a=p.parse_args()
    state=json.loads(a.state.read_text()) if a.state.exists() else {"version":1,"entries":{},"active":[]}
    if a.action=="sync":state=reconcile(json.loads(a.catalog.read_text()),state,a.policy)
    elif a.action=="batch":save(a.output,batch(state,a.limit));return
    elif a.action=="record":
        receipt=json.loads(a.receipt.read_text());record(state,receipt["queue_id"],receipt)
    else:
        row=state["entries"][a.key]
        if row["status"]!="failed":raise ValueError("Only failed trials can be retried")
        row["status"]="pending"
    save(a.state,state)
if __name__=="__main__":main()
