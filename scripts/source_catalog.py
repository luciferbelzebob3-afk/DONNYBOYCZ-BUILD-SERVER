"""Public source directory, not a binary redistribution grant."""
import json,re,sys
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
        rows[(repo.lower(),rev,sub,row["id"])]=row
    return {"schema_version":1,"applications":[rows[k] for k in sorted(rows)]}
if __name__=="__main__":
    out=Path("distribution/source-catalog.json")
    out.write_text(json.dumps(generate(json.loads(Path(sys.argv[1]).read_text())),indent=2,ensure_ascii=False)+"\n")
