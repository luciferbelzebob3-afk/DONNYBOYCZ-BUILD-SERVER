"""Synchronize the complete pinned firmware translation inventory, without inference."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REPO="luciferbelzebob3-afk/DONNYBOYCZ"
def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args]).strip().decode()
def sync(source,root=ROOT):
    revision=git(source,"rev-parse","HEAD")
    blob=git(source,"rev-parse","HEAD:.donny/memory.json")
    raw=subprocess.check_output(["git","-C",str(source),"show","HEAD:.donny/memory.json"])
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=blob:
        raise ValueError("Firmware blob mismatch")
    rows=json.loads(raw)
    if not isinstance(rows,list) or not rows:raise ValueError("Empty inventory")
    for row in rows:
        if not isinstance(row,dict) or not all(isinstance(row.get(k),str) and row[k] for k in ("id","path","source","translation","context","origin")):
            raise ValueError("Invalid firmware record")
        if not re.fullmatch("[0-9a-f]{64}",row["id"]):raise ValueError("Invalid identity")
    index=root/"memory/firmware-index.json"
    previous=json.loads(index.read_text())
    if previous["blob"]==blob:
        print("Memory unchanged; no download of AI or build needed")
        return
    old=[r for p in previous["files"] for r in json.loads((root/p).read_text())]
    if len(old)!=previous["entries"]:raise ValueError("Existing inventory incomplete")
    # Refuse silent removal of historical identities; changed translations remain
    # in Git history, but only the current snapshot is eligible for reuse.
    if {r["id"] for r in old}-{r["id"] for r in rows}:
        raise ValueError("Firmware removed historical identities; review required")
    paths=[]
    for i in range(0,len(rows),200):
        path=f"memory/firmware/{i//200:03d}.json"
        paths.append(path)
        (root/path).write_text(json.dumps(rows[i:i+200],ensure_ascii=True,indent=2)+"\n")
    for path in set(previous["files"])-set(paths):
        (root/path).unlink()
    index.write_text(json.dumps(dict(repository=REPO,revision=revision,blob=blob,entries=len(rows),unique_sources=len({r["source"] for r in rows}),files=paths),indent=2)+"\n")
    print(f"Imported {len(rows)} records")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    sync(p.parse_args().source)
