"""Measure explicitly selected C types using ARM GCC and ELF symbol sizes."""
import argparse
from sdk_compiler import settings
import json
import re
import subprocess
import tempfile
from pathlib import Path

IDENT=re.compile(r"[A-Za-z_]\w*",re.ASCII)
TYPE=re.compile(r"(?:struct |union )?[A-Za-z_]\w*",re.ASCII)
HEADER=re.compile(r"[A-Za-z0-9_./-]+\.h")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("spec",type=Path)
    p.add_argument("--sdk",type=Path,required=True)
    p.add_argument("--include",type=Path,action="append",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    spec=json.loads(a.spec.read_text())
    lines=["#include <stddef.h>"]
    for h in spec["headers"]:
        if not HEADER.fullmatch(h) or h.startswith("/") or ".." in Path(h).parts:
            raise ValueError("Invalid header")
        lines.append("#include <"+h+">")
    keys={}
    def emit(expr):
        symbol="measure_"+str(len(keys))
        keys[symbol]=expr
        lines.append("unsigned char "+symbol+"[("+expr+")+1];")
        return symbol
    layout={}
    for t,fields in spec["types"].items():
        if not TYPE.fullmatch(t) or not all(IDENT.fullmatch(f) for f in fields):
            raise ValueError("Invalid type or field")
        layout[t]={"size":emit("sizeof("+t+")"),"alignment":emit("_Alignof("+t+")"),
                   "fields":{f:emit("offsetof("+t+","+f+")") for f in fields}}
    if not layout:
        raise ValueError("No types selected")
    flags,version=settings(a.sdk)
    flags=flags+["-fno-common"]
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/"probe.c"; obj=Path(tmp)/"probe.o"
        src.write_text("\n".join(lines)+"\n")
        subprocess.run(["arm-none-eabi-gcc",*flags,*["-I"+str(x.resolve()) for x in a.include],"-c",str(src),"-o",str(obj)],check=True,timeout=60)
        out=subprocess.check_output(["arm-none-eabi-nm","-S","--defined-only",str(obj)],text=True,timeout=30)
        sizes={}
        for line in out.splitlines():
            parts=line.split()
            if len(parts)==4 and parts[3] in keys:
                sizes[parts[3]]=int(parts[1],16)-1
        if sizes.keys()!=keys.keys():
            raise ValueError("Incomplete measurements")
    result={"target":"cortex-m4","compiler":subprocess.check_output(["arm-none-eabi-gcc","--version"],text=True).splitlines()[0],"flags":flags,
            "types":{t:{"size":sizes[v["size"]],"alignment":sizes[v["alignment"]],"fields":{f:sizes[s] for f,s in v["fields"].items()}} for t,v in layout.items()}}
    a.output.write_text(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
