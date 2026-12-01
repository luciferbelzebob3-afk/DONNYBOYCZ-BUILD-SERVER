"""Read architecture flags from the verified SDK manifest, not guessed defaults."""
import json
import shlex
import subprocess
from pathlib import Path

def settings(root):
    matches=[]
    for p in root.rglob("*.json"):
        try: d=json.loads(p.read_text())
        except (ValueError,UnicodeError): continue
        if isinstance(d,dict) and {"cc_args","sdk_symbols","hardware","sdk_path_subst"}<=d.keys():
            matches.append((p,d))
    if len(matches)!=1: raise ValueError("Expected unique SDK compiler manifest")
    p,d=matches[0]
    if str(d["hardware"])!="7": raise ValueError("Wrong SDK target")
    args=shlex.split(d["cc_args"])
    flags=[x for x in args if x.startswith(("-mcpu=","-march=","-mfpu=","-mfloat-abi=","-mabi=","-std=")) or x in ("-mthumb","-marm","-fshort-enums","-fshort-wchar","-fpack-struct") or x.startswith("-fpack-struct=")]
    if "-mcpu=cortex-m4" not in flags or "-mthumb" not in flags or not any(x.startswith("-mfloat-abi=") for x in flags):
        raise ValueError("Incomplete SDK architecture flags")
    version=subprocess.check_output(["arm-none-eabi-gcc","-dumpfullversion"],text=True).strip()
    if not version.startswith(("12.3.","13.2.")): raise ValueError("Unsupported GCC version")
    return flags,version
