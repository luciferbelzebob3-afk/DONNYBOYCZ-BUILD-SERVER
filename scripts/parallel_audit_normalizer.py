#!/usr/bin/env python3
"""Konzervativní normalizace tří auditních JSON formátů; neuděluje licenční souhlasy."""
import argparse, json, re
from pathlib import Path
from urllib.parse import urlparse

AUDIT_REPO = "luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER"
AUDITS = {
 "official": ("work/audit-official-catalog", "3196d24dcf11eaae05b24d2c44f74087ad10dda8", "official-flipper-application-catalog"),
 "xmasterx": ("work/audit-xmasterx-catalog", "8c3fec437b4fa497aaa01345705cb87e68382b1c", "xmasterx-all-the-plugins"),
 "community": ("work/audit-community-firmware-apps", "b1c395dcaff46add1cda150a6325c97c9640e8c8", "community-firmware-apps"),
}
T = {"TRANSLATION_ALLOWED","TRANSLATION_REVIEW_REQUIRED","TRANSLATION_BLOCKED"}
D = {"REDISTRIBUTION_ALLOWED","REDISTRIBUTION_REVIEW_REQUIRED","REDISTRIBUTION_BLOCKED"}

def repo_from_url(value):
    if not isinstance(value,str): return None
    u=urlparse(value)
    if u.hostname not in ("github.com","www.github.com"): return None
    p=[x for x in u.path.strip("/").split("/") if x]
    return "/".join(p[:2]).removesuffix(".git") if len(p)>=2 else None

def status(value, allowed, default): return value if value in allowed else default

def spdx(value):
    if isinstance(value,str) and re.fullmatch(r"[A-Za-z0-9.+-]+",value) and value not in {
      "UNDECLARED_REVIEW_REQUIRED","UNVERIFIED_CONTENT","NOASSERTION","UNKNOWN"}: return value
    return None

def common(record, repo, branch, commit, path, upstream, author, license_value,
           translation, redistribution, dependencies, assets, notes):
    return {
      "app_id":str(record.get("app_id") or record.get("id") or path or record.get("name") or "UNKNOWN"),
      "name":str(record.get("name") or record.get("app_id") or record.get("id") or "UNKNOWN"),
      "source_repository":repo,"source_branch":branch,"source_commit":commit,
      "upstream_url":upstream,"author":author,"app_path":path or "UNKNOWN",
      "license_spdx":spdx(license_value),
      "license_evidence":{"evidence_urls":[],"license_files":[],"modification_permission":None},
      "dependencies":dependencies,"assets":assets,
      "translation_status":status(translation,T,"TRANSLATION_REVIEW_REQUIRED"),
      "redistribution_status":status(redistribution,D,"REDISTRIBUTION_REVIEW_REQUIRED"),
      "review_notes":notes,"source_record":record
    }

def audit_timestamp(raw):
    value = raw.get("generated_at") or raw.get("audit_date") or "2026-12-10"
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return value + "T00:00:00Z"
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*(?:Z|[+-]\d{2}:\d{2})", value):
        return value
    return "2026-12-10T00:00:00Z"


def normalize(kind, raw):
    result=[]
    if kind=="official":
      for a in raw.get("applications",[]):
        urls=[x for x in (a.get("license_evidence") or []) if isinstance(x,str) and x.startswith(("http://","https://"))]
        assets=[]
        for key in ("graphical_assets","audio_assets"):
          group=a.get(key) or {}
          for item in group.get("evidence",[]) if isinstance(group,dict) else []:
            if isinstance(item,dict) and item.get("path"):
              assets.append({"path":item["path"],"origin":None,"license_spdx":None})
        row=common(a,repo_from_url(a.get("original_url")),None,a.get("commit_sha"),
          a.get("manifest_path"),a.get("original_url"),a.get("author"),a.get("spdx_license"),
          a.get("translation_status"),a.get("redistribution_status"),[],assets,
          ["Oficiální audit je neúplný index Code Search, nikoli úplná inventura.",
           "Licence, závislosti a práva k assetům nebyly upstream ověřeny.",
           "Původní záznam je zachován v source_record."])
        row["catalog_manifest_path"]=a.get("manifest_path")
        row["app_path"]="UPSTREAM_PATH_UNRESOLVED/"+str(a.get("app_id") or "UNKNOWN")
        row["review_notes"].append("Cesta zdrojového kódu v upstream repozitáři nebyla zjištěna; manifest katalogu je evidován odděleně.")
        row["license_evidence"]["evidence_urls"]=urls
        dep_data = a.get("dependencies") or {}
        sub_data = a.get("submodules") or {}
        for group in (dep_data, sub_data):
          for item in group.get("items", []) if isinstance(group, dict) else []:
            name = (item.get("name") or item.get("path")) if isinstance(item, dict) else str(item)
            if name:
              row["dependencies"].append({"name": str(name), "license_spdx": None})
        result.append(row)
    elif kind=="xmasterx":
      src=raw.get("source") or {}; repo=repo_from_url(src.get("repository")) or "xMasterX/all-the-plugins"
      for a in raw.get("applications",[]):
        dep=a.get("dependencies") or {}
        declared = dep.get("declared_requires") or []
        if isinstance(declared, str):
          declared = [declared]
        deps=[{"name":str(x),"license_spdx":None} for x in
          declared+(dep.get("vendored_libraries") or [])+(dep.get("submodules") or [])]
        assets=[{"path":p,"origin":None,"license_spdx":None}
          for p in (a.get("assets") or {}).get("files",[])]
        ev=a.get("license_evidence") or {}
        row=common(a,repo,src.get("branch"),a.get("commit_sha") or src.get("commit_sha"),
          a.get("source_path"),a.get("upstream_url"),a.get("author"),None,
          (a.get("translation") or {}).get("status"),(a.get("distribution") or {}).get("status"),
          deps,assets,list(a.get("unresolved_problems") or [])+
          ["Licence kořenového repozitáře se automaticky nepřenáší na aplikaci.",
           "Licence assetů a závislostí vyžadují individuální kontrolu."])
        if ev.get("app_license_url"):
          row["license_evidence"]["evidence_urls"]=[ev["app_license_url"]]
        if ev.get("app_license_path"):
          row["license_evidence"]["unhashed_license_paths"]=[ev["app_license_path"]]
        result.append(row)
    else:
      for a in raw.get("applications",[]):
        src=a.get("source") or {}
        assets=[{"path":p,"origin":None,"license_spdx":None} for p in a.get("asset_paths",[])]
        row=common(a,src.get("repository"),src.get("ref"),
          src.get("commit_sha") or a.get("source_commit_sha"),src.get("path"),
          None,None,None,a.get("translation_status"),a.get("redistribution_status"),
          [],assets,["Licenční obsah aplikace nebyl ověřen; existence LICENSE souboru nestačí.",
          "Upstream původ a subtree vazby vyžadují ověření.",
          "Assety jsou inventarizovány, jejich licence a původ nejsou ověřeny."])
        paths = a.get("license_files") or []
        if paths:
          row["license_evidence"]["unhashed_license_paths"] = paths
        result.append(row)
    return result

def make_document(kind, raw):
    branch, commit, label = AUDITS[kind]
    return {
        "schema_version": 1,
        "audit_source": label,
        "audit_generated_at": audit_timestamp(raw),
        "source_repository": AUDIT_REPO,
        "source_branch": branch,
        "source_commit": commit,
        "source_metadata": {k: v for k, v in raw.items() if k != "applications"},
        "applications": normalize(kind, raw),
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in AUDITS: p.add_argument("--"+name,required=True,type=Path)
    p.add_argument("--output-dir",required=True,type=Path)
    args=p.parse_args(); args.output_dir.mkdir(parents=True,exist_ok=True)
    summary={}
    for kind,(branch,commit,label) in AUDITS.items():
      raw=json.loads(getattr(args,kind).read_text(encoding="utf-8"))
      doc=make_document(kind,raw)
      apps=doc["applications"]
      out=args.output_dir/(kind+".normalized.json")
      out.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
      summary[kind]={"output":str(out),"applications":len(apps),
        "translation_allowed":sum(x["translation_status"]=="TRANSLATION_ALLOWED" for x in apps),
        "translation_review_required":sum(x["translation_status"]=="TRANSLATION_REVIEW_REQUIRED" for x in apps),
        "redistribution_allowed":sum(x["redistribution_status"]=="REDISTRIBUTION_ALLOWED" for x in apps),
        "redistribution_review_required":sum(x["redistribution_status"]=="REDISTRIBUTION_REVIEW_REQUIRED" for x in apps)}
    report={"normalizer_version":1,"legal_clearance_performed":False,"sources":summary,
      "warning":"Normalizace pouze převádí strukturu. Neověřuje licence a není právním schválením."}
    (args.output_dir/"normalization-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
