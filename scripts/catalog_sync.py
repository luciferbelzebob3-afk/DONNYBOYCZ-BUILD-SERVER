"""Read approved source revisions directly from the official catalog."""
import argparse
import configparser
import subprocess
import json
import re
from pathlib import Path, PurePosixPath
import yaml
from extra_catalog import discover, external_apps

def main():
    p = argparse.ArgumentParser()
    p.add_argument("catalog", type=Path)
    p.add_argument("--revision", required=True)
    p.add_argument("--community", type=Path)
    a = p.parse_args()
    sdk = json.loads(Path("config/sdk.json").read_text())["firmware"]
    apps, skipped = [], []
    for path in sorted((a.catalog / "applications").glob("*/*/manifest.yml")):
        category, appid = path.parent.parent.name, path.parent.name
        try:
            manifest = yaml.safe_load(path.read_text())
            source = manifest["sourcecode"]
            if source["type"] != "git":
                raise ValueError("Unsupported source type")
            loc = source["location"]
            match = re.fullmatch(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?", loc["origin"])
            sha = loc["commit_sha"]
            subdir = loc.get("subdir") or "."
            if not match or not re.fullmatch(r"[a-fA-F0-9]{40}", sha):
                raise ValueError("Unsupported repository or revision")
            if PurePosixPath(subdir).is_absolute() or ".." in PurePosixPath(subdir).parts or "\\" in subdir:
                raise ValueError("Invalid source subdirectory")
            apps.append({"id":appid,"category":category,"repository":match.group(1),
                         "sha":sha.lower(),"subdir":subdir,"firmware":sdk,
                         "status":"pending_license_and_validation","manifest":path.relative_to(a.catalog).as_posix()})
        except (ValueError,TypeError,KeyError,yaml.YAMLError) as exc:
            skipped.append({"id":appid,"category":category,"reason":str(exc)})
    if a.community:
        community = a.community
        revision = subprocess.check_output(["git","-C",str(community),"rev-parse","HEAD"],text=True).strip()
        for path in sorted(community.rglob("application.fam")):
            subdir = path.parent.relative_to(community).as_posix()
            if subdir.split("/")[0] not in {"apps_source_code","base_pack","extra_pack"}:
                continue
            try:
                if not list(external_apps(path.read_text())):
                    skipped.append({"id":path.parent.name,"reason":"Not external FAP"});continue
            except (SyntaxError,ValueError) as exc:
                skipped.append({"id":path.parent.name,"reason":str(exc)});continue
            apps.append({"id":path.parent.name,"category":subdir.split("/")[0],
                         "repository":"xMasterX/all-the-plugins","sha":revision,
                         "subdir":subdir,"firmware":sdk,"source":"unleashed",
                         "status":"pending_license_and_validation"})
        modules = configparser.ConfigParser(interpolation=None)
        modules.read(community / ".gitmodules")
        tree = subprocess.check_output(["git","-C",str(community),"ls-tree","-r","HEAD"],text=True)
        links = {}
        for line in tree.splitlines():
            head, _, path = line.partition("\t")
            parts = head.split()
            if len(parts)==3 and parts[0]=="160000":
                links[path]=parts[2]
        for section in modules.sections():
            path=modules[section].get("path","")
            url=modules[section].get("url","")
            match=re.fullmatch(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?",url)
            if path not in links or not match:
                skipped.append({"id":path,"reason":"Unsupported community submodule"})
                continue
            apps.append({"id":PurePosixPath(path).name,"category":path.split("/")[0],
                         "repository":match.group(1),"sha":links[path],"subdir":".",
                         "firmware":sdk,"source":"unleashed","status":"pending_license_and_validation"})
    extra, errors = discover(sdk)
    apps.extend(extra)
    skipped.extend(errors)
    # Deduplicate identical source revisions only; app identity requires manifest verification.
    unique = {}
    for app in apps:
        app.setdefault("source","official")
        key=(app["repository"].lower(),app["sha"],app["subdir"])
        if key not in unique:
            unique[key]=app
        else:
            unique[key].setdefault("also_listed_in",[]).append(app["source"])
    apps=list(unique.values())
    if not apps:
        raise SystemExit("No supported catalog manifests found")
    Path("catalog-pending.json").write_text(json.dumps({"catalog_revision":a.revision,"applications":apps,"skipped":skipped},indent=2))
if __name__=="__main__":
    main()
