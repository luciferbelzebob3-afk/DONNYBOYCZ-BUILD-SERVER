"""Basic ARM ELF preflight, not a proof of full firmware ABI."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

def inspect(data):
    if len(data)<52 or data[:7]!=b"\x7fELF\x01\x01\x01":
        raise ValueError("Expected ELF32 little endian version 1")
    kind,machine,version=struct.unpack_from("<HHI",data,16)
    flags=struct.unpack_from("<I",data,36)[0]
    if kind!=1 or machine!=40 or version!=1 or flags>>24!=5:
        raise ValueError("Expected ARM EABI5 relocatable ELF")
    shoff=struct.unpack_from("<I",data,32)[0]
    ehsize,_,_,shsize,shnum,shstr=struct.unpack_from("<6H",data,40)
    if ehsize!=52 or shsize!=40 or not shnum or shstr>=shnum or shoff<52 or shoff+shsize*shnum>len(data):
        raise ValueError("Invalid section table")
    for n in range(shnum):
        _,typ,_,_,offset,size,*_=struct.unpack_from("<10I",data,shoff+n*shsize)
        if typ!=8 and offset+size>len(data):
            raise ValueError("Section outside file")
    return {"machine":"ARM","eabi":5,"flags":flags,"elf_preflight":True,"abi_verified":False,
            "sha256":hashlib.sha256(data).hexdigest()}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("fap",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    a.output.write_text(json.dumps(inspect(a.fap.read_bytes()),indent=2))
if __name__=="__main__":
    main()
