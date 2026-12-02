"""Public source directory, not a binary redistribution grant."""
import json,re,sys
from urllib.parse import urlsplit
from pathlib import Path
def category(a):
    import re
    explicit=str(a.get("category","")).lower()
    groups={"subghz":r"sub.?ghz|radio|433mhz","nfc":r"nfc|mifare","rfid":r"rfid|125khz","infrared":r"infrared|\bir\b","gpio":r"gpio|uart|spi|i2c|esp32","ibutton":r"ibutton|onewire","bluetooth":r"bluetooth|\bble\b","usb":r"usb|badusb","games":r"games?|tetris|snake|chess|doom|emulator","media":r"media|music|audio|video|image"}
    for key, pattern in groups.items():
        if re.search(pattern,explicit): return key
    context=" ".join(str(a.get(k,"")) for k in ("name","id","subdir","description","repository"))
    context=re.sub(r"[_/-]"," ",context.lower())
    for key,pattern in groups.items():
        if re.search(pattern,context): return key
    return "tools"

def generate(report):
    rows={}
    for a in report["applications"]:
        repo=a.get("repository","");rev=a.get("sha","");sub=a.get("subdir",".")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo) or not re.fullmatch(r"[a-f0-9]{40}",rev):continue
        if not isinstance(sub,str) or not re.fullmatch(r"[A-Za-z0-9_./ -]+",sub) or sub.startswith("/") or ".." in sub.split("/"):continue
        lic=a.get("license_review") or {}
        spdx=lic.get("spdx")
        known=isinstance(spdx,str) and spdx not in {"NOASSERTION","NONE","OTHER"} and bool(re.fullmatch(r"[A-Za-z0-9.+-]+",spdx))
        owner=repo.split("/")[0]
        row={"id":str(a.get("id","")),"repository":repo,"revision":rev,"subdir":sub,"source_url":"https://github.com/"+repo,"source_revision_url":"https://github.com/"+repo+"/tree/"+rev,"repository_owner":owner,"repository_owner_url":"https://github.com/"+owner,"license":spdx if known else None,"license_information":("Licence repozitare: "+spdx) if known else "Licence nebyla nalezena nebo overena","distribution_mode":"source_link","owner_approved":False,"category":category(a),"name":a.get("name") or a.get("id"),"source":a.get("source","unknown"),"license_status":lic.get("status","pending_review")}
        row.update(language="original",translated=False,install_mode="request_build",install_url=None,install_label="Instalovat",warning="Ceska verze zatim neni pripravena; licence a kompatibilita vyzaduji kontrolu.",direct_install=False)
        rows[(repo.lower(),rev,sub,row["id"])]=row
    return {"schema_version":1,"applications":[rows[k] for k in sorted(rows)]}
def combined(source,released):
    # Only verified published binaries override an exact source identity.
    entries={(r["repository"].lower(),r["revision"],r["id"]):dict(r) for r in source["applications"]}
    for r in released["applications"]:
        key=(r["repository"].lower(),r["revision"],r["id"])
        entries[key]=dict({**entries.get(key,{}),**r},distribution_mode="donny_release",install_mode="download_fap",install_url=r["download_url"],install_label="Instalovat",direct_install=True,language="cs",translated=True)
    return {"schema_version":1,"applications":[entries[k] for k in sorted(entries)]}
if __name__=="__main__":
    out=Path("distribution/source-catalog.json")
    source=generate(json.loads(Path(sys.argv[1]).read_text()))
    out.write_text(json.dumps(source,indent=2,ensure_ascii=False)+"\n")
    from distribution_catalog import generate as verified_releases
    releases=verified_releases(json.loads(Path("config/distribution-releases.json").read_text()),json.loads(Path("config/publication-approvals.json").read_text()))
    Path("distribution/install-catalog.json").write_text(json.dumps(combined(source,releases),indent=2,ensure_ascii=False)+"\n")
