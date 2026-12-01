"""Normalize only the known legacy SDK branding in deployed working files."""
import hashlib,json,re
from pathlib import Path
BAD=re.compile(r"(?<!\S)-DFW_ORIGIN_DONNY BOY(?!\S)")
def normalize(home):
    root=Path(home)/"current"
    manifests=list(root.rglob("sdk.opts"))
    if len(manifests)!=1:raise ValueError("Expected one deployed sdk.opts")
    p=manifests[0]
    if p.is_symlink():raise ValueError("Unexpected SDK manifest symlink")
    before=p.read_bytes()
    data=json.loads(before)
    changes=0
    for key in ("cc_args","cpp_args","linker_args"):
        value=data.get(key)
        if isinstance(value,str):
            data[key],n=BAD.subn("-DFW_ORIGIN_DONNY_BOY",value);changes+=n
        elif isinstance(value,list):
            out=[];i=0
            while i<len(value):
                if value[i:i+2]==["-DFW_ORIGIN_DONNY","BOY"]:
                    out.append("-DFW_ORIGIN_DONNY_BOY");i+=2;changes+=1
                else:
                    v=value[i]
                    if isinstance(v,str):
                        v,n=BAD.subn("-DFW_ORIGIN_DONNY_BOY",v);changes+=n
                    out.append(v);i+=1
            data[key]=out
    if changes:p.write_text(json.dumps(data,indent=2))
    return {"changes":changes,"before":hashlib.sha256(before).hexdigest(),"after":hashlib.sha256(p.read_bytes()).hexdigest()}
