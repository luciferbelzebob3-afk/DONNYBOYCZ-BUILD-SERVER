"""Read architecture flags from the verified SDK manifest, not guessed defaults."""
import json
import shlex
import subprocess
from pathlib import Path

def settings(root):
    matches=[]
    for p in sorted(set(root.rglob("sdk.opts")) | set(root.rglob("*.json"))):
        try: d=json.loads(p.read_text())
        except (ValueError,UnicodeError): continue
        if isinstance(d,dict) and {"cc_args","sdk_symbols","hardware","sdk_path_subst"}<=d.keys():
            matches.append((p,d))
    if len(matches)!=1: raise ValueError("Expected unique SDK compiler manifest; found "+str([str(p) for p,d in matches]))
    p,d=matches[0]
    if str(d["hardware"])!="7": raise ValueError("Wrong SDK target")
    token=d["sdk_path_subst"]
    if not isinstance(token,str) or not token: raise ValueError("Missing SDK placeholder")
    args=shlex.split(d["cc_args"])
    # Legacy SDK branding emitted an invalid standalone BOY token.
    # Normalize only this exact known pair; do not silently drop other arguments.
    for i in range(len(args)-1):
        if args[i:i+2]==["-DFW_ORIGIN_DONNY","BOY"]:
            args[i:i+2]=["-DFW_ORIGIN_DONNY_BOY"]
            break
    flags=[]
    for arg in args:
        arg=arg.replace(token,str(p.parent.resolve()))
        if arg.startswith(("@","-fplugin","-specs","--specs","-wrapper","-B","-Wp,","-Xpreprocessor")) or arg in ("-o","-c","-E","-S"):
            raise ValueError("Unsupported SDK compiler argument: "+arg)
        if "SDK_ROOT_DIR" in arg or "$" in arg:
            raise ValueError("Unresolved SDK argument")
        flags.append(arg)
    if "-mcpu=cortex-m4" not in flags or "-mthumb" not in flags or not any(x.startswith("-mfloat-abi=") for x in flags):
        raise ValueError("Incomplete SDK architecture flags")
    version=subprocess.check_output(["arm-none-eabi-gcc","-dumpfullversion"],text=True).strip()
    if not version.startswith(("12.3.","13.2.")): raise ValueError("Unsupported GCC version")
    return flags,version
