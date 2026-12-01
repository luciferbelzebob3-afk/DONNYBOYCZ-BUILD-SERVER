import json, os, re, urllib.request
from pathlib import Path

def get(url):
    req = urllib.request.Request(url, headers={"Accept":"application/vnd.github+json","Authorization":"Bearer "+os.environ["GH_TOKEN"]})
    with urllib.request.urlopen(req,timeout=30) as response:
        return json.load(response)

def main():
    apps=json.loads(Path("config/catalog.json").read_text())["applications"]
    sdk=json.loads(Path("config/sdk.json").read_text())["firmware"]
    pending=[]
    for app in apps:
        repo=app["repository"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo):
            raise ValueError("Invalid repository")
        info=get("https://api.github.com/repos/"+repo)
        if info["private"] or not info.get("license") or info["license"]["spdx_id"] not in {"MIT","Apache-2.0","BSD-2-Clause","BSD-3-Clause","GPL-3.0","GPL-3.0-only","GPL-3.0-or-later","GPL-2.0","GPL-2.0-only","GPL-2.0-or-later"}:
            continue
        sha=get("https://api.github.com/repos/"+repo+"/commits/"+urllib.parse.quote(info["default_branch"],safe=""))["sha"]
        pending.append({"repository":repo,"sha":sha,"firmware":sdk,"license":info["license"]["spdx_id"]})
    Path("catalog-pending.json").write_text(json.dumps(pending,indent=2))
if __name__=="__main__":
    import urllib.parse
    main()
