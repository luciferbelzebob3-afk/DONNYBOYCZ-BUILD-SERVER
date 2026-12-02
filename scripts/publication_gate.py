"""Review gate for a specific immutable FAP. No self-issued approval."""
import hashlib,json,re
from pathlib import Path
REQUIRED=("provenance","license","dependencies","abi","translation","layout","device_test")
def evaluate(meta,validation,approval):
    blockers=[]
    for field in ("sha256","sdk_sha256"):
        if not re.fullmatch("[a-f0-9]{64}",meta.get(field,"")) or approval.get(field)!=meta.get(field):
            blockers.append("mismatch:"+field)
    if not validation.get("metadata_valid"):blockers.append("metadata")
    if approval.get("api_version")!=validation.get("api_version"):blockers.append("api_version")
    if not re.fullmatch("[a-f0-9]{40}",approval.get("revision","")):blockers.append("revision")
    if not re.fullmatch("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",approval.get("repository","")):blockers.append("repository")
    for field in REQUIRED:
        evidence=approval.get("reviews",{}).get(field,{})
        if evidence.get("status")!="passed" or not isinstance(evidence.get("reference"),str) or not evidence["reference"].strip():
            blockers.append(field)
    return {"review_complete":not blockers,"blockers":blockers,"publication_allowed":False}
def review(meta,validation,registry):
    approval=registry.get(meta["sha256"],{})
    return evaluate(meta,validation,approval)
