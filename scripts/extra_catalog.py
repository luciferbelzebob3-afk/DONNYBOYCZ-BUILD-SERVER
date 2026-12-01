"""Discover additional sources without executing manifests or linked code."""
import ast
import json
import os
import re
import urllib.request
import functools
from pathlib import Path
from urllib.parse import quote

@functools.lru_cache(maxsize=2048)
def get(path, raw=False):
    req=urllib.request.Request("https://api.github.com/"+path,headers={
        "Authorization":"Bearer "+os.environ["GH_TOKEN"],
        "Accept":"application/vnd.github.raw+json" if raw else "application/vnd.github+json"})
    with urllib.request.urlopen(req,timeout=20) as response:
        return response.read().decode() if raw else json.load(response)

def external_apps(text):
    tree=ast.parse(text)
    for node in tree.body:
        if not isinstance(node,ast.Expr) or not isinstance(node.value,ast.Call):
            continue
        call=node.value
        if not isinstance(call.func,ast.Name) or call.func.id!="App":
            continue
        fields={kw.arg:kw.value for kw in call.keywords}
        kind=fields.get("apptype")
        if isinstance(kind,ast.Attribute) and isinstance(kind.value,ast.Name) and kind.value.id=="FlipperAppType" and kind.attr=="EXTERNAL":
            appid=fields.get("appid")
            if isinstance(appid,ast.Constant) and isinstance(appid.value,str):
                yield appid.value

def discover(sdk):
    config=json.loads(Path("config/catalog.json").read_text())
    apps, links, errors=[],[],[]
    for source in config["additional_sources"]:
        repo=source["repository"]
        try:
            revision=get("repos/"+repo+"/branches/"+quote(source["branch"],safe=""))["commit"]["sha"]
            if source["kind"]=="discovery":
                readme=get("repos/"+repo+"/readme?ref="+revision,raw=True)
                for linked in sorted(set(re.findall(r'https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)',readme))):
                    if linked.lower()!=repo.lower():
                        links.append({"repository":linked.removesuffix(".git"),"discovered_in":repo,"revision":revision,"status":"unverified"})
                continue
            tree=get("repos/"+repo+"/git/trees/"+revision+"?recursive=1")
            if tree.get("truncated"):
                raise ValueError("Incomplete tree")
            for item in tree["tree"]:
                path=item["path"]
                if item["type"]!="blob" or not path.endswith("/application.fam"):
                    continue
                try:
                    manifest=get("repos/"+repo+"/contents/"+quote(path,safe="/")+"?ref="+revision,raw=True)
                    for appid in external_apps(manifest):
                        apps.append({"id":appid,"repository":repo,"sha":revision,
                                     "subdir":str(Path(path).parent),"category":"community",
                                     "source":repo,"firmware":sdk,"status":"pending_license_and_validation"})
                except (SyntaxError,ValueError) as exc:
                    errors.append({"source":repo,"path":path,"reason":str(exc)})
        except Exception as exc:
            errors.append({"source":repo,"reason":str(exc)})
    Path("catalog-discovery.json").write_text(json.dumps({"links":links,"errors":errors},indent=2))
    return apps,errors
