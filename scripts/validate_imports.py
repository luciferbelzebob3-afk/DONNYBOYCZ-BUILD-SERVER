"""Inspect ARM ELF symbol imports and relocation references, fail closed."""
import argparse
import json
import struct
from pathlib import Path
from validate_abi import inspect
from validate_api import load

def validate(data,exports):
    report=inspect(data)
    shoff=struct.unpack_from("<I",data,32)[0]
    count=struct.unpack_from("<H",data,48)[0]
    sections=[struct.unpack_from("<10I",data,shoff+i*40) for i in range(count)]
    tables={}
    imports=set()
    for i,s in enumerate(sections):
        if s[1]!=2:
            continue
        if s[9]!=16 or s[5]%16 or s[6]>=count or sections[s[6]][1]!=3:
            raise ValueError("Invalid symbol table")
        strings=sections[s[6]]
        names=data[strings[4]:strings[4]+strings[5]]
        syms=[]
        for off in range(s[4],s[4]+s[5],16):
            name,value,size,info,other,idx=struct.unpack_from("<IIIBBH",data,off)
            end=names.find(b"\0",name)
            if end<0:
                raise ValueError("Invalid symbol name")
            n=names[name:end].decode("utf-8")
            syms.append(n)
            if idx==0 and n and info>>4 in (1,2):
                imports.add(n)
        tables[i]=syms
    if not tables:
        raise ValueError("No symbol table")
    kinds=set()
    for s in sections:
        if s[1] not in (4,9):
            continue
        width=12 if s[1]==4 else 8
        if s[9]!=width or s[5]%width or s[6] not in tables or not 0<s[7]<count:
            raise ValueError("Invalid relocation table")
        for off in range(s[4],s[4]+s[5],width):
            addr,info=struct.unpack_from("<II",data,off)
            if info>>8>=len(tables[s[6]]) or addr>=sections[s[7]][5]:
                raise ValueError("Invalid relocation reference")
            kinds.add(info&255)
    missing=sorted(imports-set(exports))
    return {**report,"imports":sorted(imports),"missing_exports":missing,"relocation_types":sorted(kinds),
            "imports_match":not missing,"relocation_semantics_verified":False,"publication_allowed":False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("fap",type=Path)
    p.add_argument("api_csv",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    version,exports=load(a.api_csv)
    result=validate(a.fap.read_bytes(),exports)
    result["api_version"]=version
    a.output.write_text(json.dumps(result,indent=2))
    if result["missing_exports"]:
        raise SystemExit("Unresolved SDK imports")
if __name__=="__main__":
    main()
