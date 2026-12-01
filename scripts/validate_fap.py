"""FAP v1 metadata and fast relocation checks based on DONNY BOY loader."""
import struct
from validate_abi import inspect
from validate_imports import validate

SUPPORTED={2,3,10,28,30,38,47,48}
def gnu_hash(name):
    h=5381
    for c in name:
        h=(h*33+ord(c))&0xffffffff
    return h

def check(data,exports,api_version,target=7):
    inspect(data)
    off=struct.unpack_from("<I",data,32)[0]
    count,idx=struct.unpack_from("<HH",data,48)
    sections=[struct.unpack_from("<10I",data,off+i*40) for i in range(count)]
    def payload(s):
        return data[s[4]:s[4]+s[5]]
    strings=payload(sections[idx])
    names={}
    for i,s in enumerate(sections):
        end=strings.find(b"\0",s[0])
        if end<0: raise ValueError("Invalid section name")
        name=strings[s[0]:end].decode("ascii")
        if name in names: raise ValueError("Duplicate section")
        names[name]=i
    meta=payload(sections[names[".fapmeta"]])
    if len(meta)!=struct.calcsize("<IIIhHI32s?32s"): raise ValueError("Invalid FAP metadata size")
    magic,version,api,hw,stack,appver,name,icon,_=struct.unpack("<IIIhHI32s?32s",meta)
    major,minor=map(int,api_version.split("."))
    if magic!=0x52474448 or version!=1 or hw!=target or api!=((major<<16)|minor) or not stack or not name.rstrip(b"\0"):
        raise ValueError("Incompatible FAP metadata")
    hashes={}
    for symbol in exports:
        hashes.setdefault(gnu_hash(symbol),[]).append(symbol)
    records=0
    for name,i in names.items():
        if not name.startswith(".fast.rel") or name.startswith(".fast.rel.ARM."): continue
        dest=sections[names[name[len(".fast.rel"):]]]
        blob=payload(sections[i])
        pos=0
        def read(n):
            nonlocal pos
            if pos+n>len(blob): raise ValueError("Truncated fast relocation")
            value=int.from_bytes(blob[pos:pos+n],"little");pos+=n
            return value
        if read(1)!=1: raise ValueError("Unsupported fast relocation version")
        n=read(4)
        for _ in range(n):
            tag=read(1);ref=read(4)
            if tag&127 not in SUPPORTED: raise ValueError("Unsupported relocation type")
            if tag&128:
                value=read(4)
                if not 0<ref<count or not sections[ref][2]&2 or (value&~1)>sections[ref][5]:
                    raise ValueError("Invalid relocation section reference")
            elif len(hashes.get(ref,[]))!=1:
                raise ValueError("Missing or ambiguous hashed export")
            k=read(4)
            if k>(len(blob)-pos)//3: raise ValueError("Invalid relocation count")
            for _ in range(k):
                if read(3)+4>dest[5]: raise ValueError("Relocation outside target")
            records+=1
        if pos!=len(blob): raise ValueError("Trailing relocation data")
    # Standard tables may be stripped from compact FAPs.
    standard=None
    if any(s[1]==2 for s in sections):
        standard=validate(data,exports)
        if standard["missing_exports"]: raise ValueError("Missing standard exports")
    elif any(s[1] in (4,9) for s in sections):
        raise ValueError("Standard relocations without symbol table")
    return {"metadata_valid":True,"fast_records":records,"standard":standard,
            "api_version":api_version,"abi_verified":False,"publication_allowed":False}
