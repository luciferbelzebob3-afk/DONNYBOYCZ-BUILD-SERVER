"""Public source directory, not a binary redistribution grant."""
import json,re,sys
from urllib.parse import urlsplit
from pathlib import Path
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
        row={"id":str(a.get("id","")),"repository":repo,"revision":rev,"subdir":sub,"source_url":"https://github.com/"+repo,"source_revision_url":"https://github.com/"+repo+"/tree/"+rev,"repository_owner":owner,"repository_owner_url":"https://github.com/"+owner,"license":spdx if known else None,"license_information":("Licence repozitare: "+spdx) if known else "Licence nebyla nalezena nebo overena","distribution_mode":"source_link","owner_approved":True}
        row.update(language="original",translated=False,install_mode="original_provider",install_url=None,install_label="Instalovat",warning="Tato aplikace neni prelozena do cestiny. Opravneni k uprave nebo redistribuci nebylo dolozeno. Instalace probiha v aplikaci, pokud je dostupny kompatibilni FAP.",direct_install=False)
        rows[(repo.lower(),rev,sub,row["id"])]=row
    return {"schema_version":1,"applications":[rows[k] for k in sorted(rows)]}
def combined(source,released):
    # Only verified published binaries override an exact source identity.
    entries={(r["repository"].lower(),r["revision"],r["id"]):dict(r) for r in source["applications"]}
    for r in released["applications"]:
        key=(r["repository"].lower(),r["revision"],r["id"])
        entries[key]=dict(r,distribution_mode="donny_release",install_mode="download_fap",install_url=r["download_url"],install_label="Instalovat",direct_install=True,language="cs",translated=True)
    return {"schema_version":1,"applications":[entries[k] for k in sorted(entries)]}
if __name__=="__main__":
    out=Path("distribution/source-catalog.json")
    source=generate(json.loads(Path(sys.argv[1]).read_text()))
    out.write_text(json.dumps(source,indent=2,ensure_ascii=False)+"\n")
    from distribution_catalog import generate as verified_releases
    releases=verified_releases(json.loads(Path("config/distribution-releases.json").read_text()),json.loads(Path("config/publication-approvals.json").read_text()))
    Path("distribution/install-catalog.json").write_text(json.dumps(combined(source,releases),indent=2,ensure_ascii=False)+"\n")
