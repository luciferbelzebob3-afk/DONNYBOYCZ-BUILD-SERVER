"""Read-only catalog triage; never grants release approval."""
import argparse
import collections
import json
import re
from pathlib import Path
from extra_catalog import get, external_apps
from urllib.parse import quote

REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
SHA = re.compile(r"[0-9a-f]{40}")
LICENSES = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0-only", "GPL-3.0-or-later", "MPL-2.0"}

def duplicate(apps):
    groups = {}
    for app in apps:
        key = (app["repository"].lower(), app["sha"], app.get("subdir", "."))
        if key not in groups:
            groups[key] = dict(app)
        else:
            groups[key].setdefault("also_listed_in", []).append(app.get("source", "unknown"))
    ids = collections.defaultdict(list)
    for app in groups.values():
        ids[app.get("verified_appid", app["id"])].append(app)
    for group in ids.values():
        if len(group) > 1:
            for app in group:
                app["identity_conflict"] = True
    return list(groups.values())

def license_check(app):
    repo, sha = app["repository"], app["sha"]
    if not REPO.fullmatch(repo) or not SHA.fullmatch(sha):
        raise ValueError("Invalid source identity")
    data = get("repos/" + repo + "/license?ref=" + sha)
    spdx = (data.get("license") or {}).get("spdx_id")
    return {"spdx": spdx, "path": data.get("path"), "blob": data.get("sha"),
            "status": "needs_dependency_and_asset_review" if spdx in LICENSES else "blocked",
            "publication_allowed": False}

def discover_links(links, limit):
    results = []
    for repo in sorted({x["repository"] for x in links if REPO.fullmatch(x["repository"])})[:limit]:
        try:
            info = get("repos/" + repo)
            if info.get("private") or info.get("archived"):
                continue
            sha = get("repos/" + repo + "/commits/" + quote(info["default_branch"], safe=""))["sha"]
            tree = get("repos/" + repo + "/git/trees/" + sha + "?recursive=1")
            if tree.get("truncated"):
                raise ValueError("Incomplete tree")
            for item in tree["tree"]:
                path = item["path"]
                if item["type"] != "blob" or Path(path).name != "application.fam":
                    continue
                manifest = get("repos/" + repo + "/contents/" + quote(path, safe="/") + "?ref=" + sha, raw=True)
                for appid in external_apps(manifest):
                    results.append({"id": appid, "verified_appid": appid, "repository": repo,
                                    "sha": sha, "subdir": str(Path(path).parent),
                                    "source": "discovery", "status": "pending_license_and_validation"})
        except Exception as exc:
            results.append({"repository": repo, "error": str(exc)})
    return results

def porting_report(log, symbols):
    # Diagnostic hints only; no speculative source modifications.
    missing = sorted(set(re.findall(r"(?:undefined reference to|implicit declaration of function)\s+[\x60'‘]([A-Za-z_]\w*)", log)))
    return {"missing_symbols": [{"symbol": s, "in_sdk_export_list": s in symbols} for s in missing],
            "status": "needs_review", "patch_applied": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", type=Path, default=Path("catalog-pending.json"))
    p.add_argument("--links", type=Path, default=Path("catalog-discovery.json"))
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--build-log", type=Path)
    p.add_argument("--sdk-symbols", type=Path)
    a = p.parse_args()
    catalog = json.loads(a.catalog.read_text())
    links = json.loads(a.links.read_text()).get("links", [])
    found = discover_links(links, max(0, min(a.limit, 50)))
    apps = duplicate(catalog["applications"] + [x for x in found if "id" in x])
    for app in apps:
        app.setdefault("firmware", json.loads(Path("config/sdk.json").read_text())["firmware"])
    for app in apps[:max(0,min(a.limit,50))]:
        try:
            app["license_review"] = license_check(app)
        except Exception as exc:
            app["license_review"] = {"status":"blocked","error":str(exc),"publication_allowed":False}
    report = {"applications":apps,"discovery_errors":[x for x in found if "error" in x],"publication_allowed":False}
    if a.build_log and a.sdk_symbols:
        report["porting"] = porting_report(a.build_log.read_text(),set(a.sdk_symbols.read_text().splitlines()))
    Path("catalog-agent-report.json").write_text(json.dumps(report,indent=2))
if __name__ == "__main__":
    main()
