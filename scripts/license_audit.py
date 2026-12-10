"""Conservative per-app license audit; static dependency hints never imply legal clearance."""
import hashlib,json,sys
from pathlib import Path
from license_policy import classify

def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    evidence_path,dependency_path,output_path,subdir=sys.argv[1:]
    evidence=json.loads(Path(evidence_path).read_text())
    dependencies=json.loads(Path(dependency_path).read_text())
    approvals=json.loads(Path("config/license-review-approvals.json").read_text())
    sub=Path(subdir)
    files=evidence.get("files",[])
    app_files=[x for x in files if sub==Path(".") or Path(x["path"]).is_relative_to(sub)]
    repo_license=evidence.get("repository_license",{})
    spdx=repo_license.get("spdx")
    classification=classify(spdx)
    counts=dependencies.get("counts",{})
    unresolved={k:int(counts.get(k,0)) for k in ("candidate_only","unresolved","ambiguous")}
    key=evidence.get("repository","")+"@"+evidence.get("revision","")+"#"+subdir
    approval=approvals.get(key,{})
    evidence_hash=file_sha(evidence_path)
    dependency_hash=file_sha(dependency_path)
    blockers=[]
    if classification["status"]=="blocked": blockers.append("unknown_or_unlisted_repository_license")
    if not app_files: blockers.append("no_license_or_notice_file_inside_app_scope")
    if any(unresolved.values()): blockers.append("unresolved_or_ambiguous_include_dependencies")
    if approval.get("license_evidence_sha256")!=evidence_hash: blockers.append("license_evidence_not_reviewed_for_this_revision")
    if approval.get("dependency_report_sha256")!=dependency_hash: blockers.append("dependency_report_not_reviewed_for_this_revision")
    if approval.get("dependency_review")!="passed": blockers.append("dependency_review_required")
    if approval.get("asset_review")!="passed": blockers.append("asset_license_review_required")
    if approval.get("obligations_review")!="passed": blockers.append("license_obligations_review_required")
    if not approval.get("reviewer") or not approval.get("reviewed_at"): blockers.append("reviewer_and_review_date_required")
    # Include graph covers headers only; it cannot establish licenses for linked libraries,
    # generated code, submodules, firmware assets, fonts, or binary resources.
    cleared=not blockers
    report={"schema_version":1,"repository":evidence.get("repository"),
        "revision":evidence.get("revision"),"spdx":spdx,
        "license_class":classification,"repository_license_files":files,
        "app_scope_license_files":app_files,"dependency_include_counts":counts,
        "unresolved_include_counts":unresolved,
        "dependency_scan":"static_header_include_scan_only",
        "asset_scan":"manual_revision_bound_attestation",
        "review":{"reviewer":approval.get("reviewer"),"reviewed_at":approval.get("reviewed_at"),
            "approval_key":key,"license_evidence_sha256":evidence_hash,
            "dependency_report_sha256":dependency_hash},
        "blockers":blockers,"status":"cleared" if cleared else "blocked",
        "publication_allowed":cleared,
        "limitations":[
            "A repository license does not automatically prove that every nested application is covered.",
            "Header include analysis is not a complete software bill of materials.",
            "Binary assets, fonts, images, submodules, generated files, and linked libraries need explicit provenance and license review."
        ]}
    Path(output_path).write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":main()
