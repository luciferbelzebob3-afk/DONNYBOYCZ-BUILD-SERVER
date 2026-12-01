"""Static include graph; unresolved and conditional includes remain explicit."""
import re
from pathlib import Path
INCLUDE=re.compile(rb'(?m)^([ \t]*#[ \t]*include[ \t]*)([<"])([^>"\r\n]+)([>"])')
def graph(app,sdk,include_dirs=()):
    app=app.resolve();sdk=sdk.resolve()
    roots=[app,*[Path(x).resolve() for x in include_dirs],sdk]
    nodes={};pending=[p for p in app.rglob("*") if p.is_file() and not p.is_symlink() and p.suffix in {".c",".h",".cpp",".hpp",".cc"}]
    while pending:
        p=pending.pop().resolve()
        if str(p) in nodes:continue
        edges=[];nodes[str(p)]=edges
        for m in INCLUDE.finditer(p.read_bytes()):
            token=m[3].decode("utf-8",errors="replace")
            search=([p.parent] if m[2]==b'"' else [])+roots
            hits=[]
            for base in search:
                q=(base/token).resolve()
                if (q.is_relative_to(app) or q.is_relative_to(sdk)) and q.is_file() and q not in hits:hits.append(q)
            edge={"token":token,"resolved":str(hits[0]) if hits else None,"alternatives":[str(x) for x in hits[1:]]}
            edges.append(edge)
            if hits:pending.append(hits[0])
    return nodes
