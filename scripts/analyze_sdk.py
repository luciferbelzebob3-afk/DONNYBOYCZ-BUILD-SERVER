"""Offline SDK comparison. Produces review candidates, never activates rules."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import re

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inventory(root):
    result = {}
    for p in sorted(root.rglob("*.h")):
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root.resolve()):
            continue
        data = p.read_bytes()
        result[p.relative_to(root).as_posix()] = {
            "sha256": digest(data),
            "declarations": sorted(set(re.findall(
                r"(?m)^[ \t]*[A-Za-z_][\w \t*]*\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*;",
                data.decode("utf-8", errors="replace"))))
        }
    return result

def compare(target, source, name):
    by_hash = defaultdict(list)
    for path, meta in target.items():
        by_hash[meta["sha256"]].append(path)
    candidates, changed = [], []
    for path, meta in source.items():
        if path in target:
            if target[path]["sha256"] != meta["sha256"]:
                changed.append({"header": path,
                    "removed_declaration_hints": sorted(set(meta["declarations"]) - set(target[path]["declarations"])),
                    "added_declaration_hints": sorted(set(target[path]["declarations"]) - set(meta["declarations"]))})
            continue
        matches = by_hash[meta["sha256"]]
        if len(matches) == 1:
            candidates.append({"source":name,"old_header":path,"new_header":matches[0],
                "header_sha256":meta["sha256"],"status":"needs_review",
                "evidence":"identical_header_bytes"})
    return candidates, changed

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--target", type=Path, required=True)
    p.add_argument("--sdk-archive", type=Path, required=True)
    p.add_argument("--source", action="append", nargs=2, metavar=("NAME","PATH"), required=True)
    p.add_argument("--output", type=Path, default=Path("porting-analysis.json"))
    a = p.parse_args()
    target = inventory(a.target)
    if not target:
        p.error("Target header inventory is empty")
    report = {"sdk_sha256":digest(a.sdk_archive.read_bytes()),"target_headers":len(target),
              "candidates":[],"comparisons":[],"activation_allowed":False}
    for name, path in a.source:
        source = inventory(Path(path))
        if not source:
            p.error("Empty source inventory: "+name)
        candidates, changed = compare(target, source, name)
        report["candidates"].extend(candidates)
        report["comparisons"].append({"source":name,"headers":len(source),"changed_headers":changed})
    a.output.write_text(json.dumps(report,indent=2)+"\n")
if __name__ == "__main__":
    main()
