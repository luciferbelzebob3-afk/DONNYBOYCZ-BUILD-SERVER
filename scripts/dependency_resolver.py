"""Advisory include analysis; the actual compiler remains authoritative."""
import argparse,json,re
from pathlib import Path
INCLUDE=re.compile(rb'(?m)^([ \t]*#[ \t]*include[ \t]*)([<"])([^>"\r\n]+)([>"])')
SKIP={".git","dist","build",".ufbt","__pycache__"}
SUFFIX={".c",".h",".cpp",".hpp",".cc",".hh",".cxx"}
def files(root):
    return sorted(p for p in root.rglob("*") if p.is_file() and not p.is_symlink()
                  and not SKIP.intersection(p.relative_to(root).parts)
                  and p.resolve().is_relative_to(root))
def graph(app,sdk,include_dirs=()):
    app=app.resolve();sdk=sdk.resolve()
    roots=[app,*[Path(x).resolve() for x in include_dirs],sdk]
    if any(not (p.is_relative_to(app) or p.is_relative_to(sdk)) for p in roots):
        raise ValueError("Include root outside app or SDK")
    inventory=files(app)+files(sdk)
    headers={}
    for p in inventory:
        if p.suffix in {".h",".hpp",".hh",".inc"}:
            headers.setdefault(p.name,[]).append(p)
    nodes={};pending=[p for p in files(app) if p.suffix in SUFFIX]
    while pending:
        p=pending.pop().resolve()
        if str(p) in nodes:continue
        edges=[];nodes[str(p)]=edges
        for m in INCLUDE.finditer(p.read_bytes()):
            if (m[2],m[4]) not in {(b'<',b'>'),(b'"',b'"')}:continue
            token=m[3].decode("utf-8",errors="replace")
            path=Path(token)
            search=([p.parent] if m[2]==b'"' else [])+roots
            hits=[]
            if not path.is_absolute():
                for base in search:
                    q=(base/token).resolve()
                    if (q.is_relative_to(app) or q.is_relative_to(sdk)) and q.is_file() and q not in hits:hits.append(q)
            candidates=[] if path.is_absolute() or ".." in path.parts else [q for q in headers.get(path.name,[]) if q.as_posix().endswith("/"+token)]
            status=("ambiguous" if len(hits)>1 else ("app" if hits[0].is_relative_to(app) else "sdk")) if hits else ("candidate_only" if candidates else "unresolved")
            edges.append({"token":token,"resolved":str(hits[0]) if hits else None,
                          "alternatives":[str(x) for x in hits[1:]],"candidates":[str(x) for x in candidates if x not in hits],
                          "status":status,"line":p.read_bytes()[:m.start()].count(b"\n")+1})
            if hits:pending.append(hits[0])
    return nodes
def report(app,sdk,include_dirs=()):
    nodes=graph(app,sdk,include_dirs)
    counts={}
    for edges in nodes.values():
        for e in edges:counts[e["status"]]=counts.get(e["status"],0)+1
    return {"schema":1,"advisory":True,"counts":counts,"graph":nodes,
            "limitations":["Conditional and macro includes are not evaluated","Candidate paths are not compiler include paths","System and generated headers may be unresolved"],
            "publication_allowed":False}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("app",type=Path);p.add_argument("sdk",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--include",action="append",default=[])
    a=p.parse_args()
    a.output.write_text(json.dumps(report(a.app,a.sdk,a.include),indent=2))
if __name__=="__main__":main()
