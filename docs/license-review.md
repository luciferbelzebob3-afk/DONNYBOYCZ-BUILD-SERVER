# License review and redistribution gates

The repository-level source index is maintained in [source-license-registry.md](source-license-registry.md), with machine-readable entries in `config/source-license-registry.json`. It is a discovery and triage aid only; the revision-bound per-app audit below remains authoritative.

The build server separates administrative permission from technical/legal evidence. The owner's blanket approval does not establish that a third-party app or its assets may be redistributed.

## Automated evidence

For every pinned source revision, the trial workflow records:
- GitHub repository SPDX metadata and the exact pinned revision;
- hashes and paths of license/notice/copyright files found in the checkout;
- a per-app-scope check for applicable license documents;
- static header-include diagnostics, explicitly labelled as incomplete.

The generated `license-audit.json` is included in the source/license bundle. It records unresolved include paths and explicitly identifies gaps that the scanner cannot assess.

## Publication policy

- `notice`: may proceed only after required notices are included and dependency/asset review is cleared.
- `additional_notice`: remains blocked until the reviewer records that additional attribution and notice conditions are satisfied.
- `source`: remains blocked until the reviewer records that reciprocal/source-disclosure obligations are satisfied.
- Missing, unknown, deprecated, or unlisted identifiers remain blocked; they are never guessed from repository names or README text.
- A repository-level license is not automatically treated as proof that every nested app, dependency, font, image, firmware asset, submodule, or generated file has the same license.

The current static include scan is not a complete SBOM and does not establish binary linkage or asset provenance. It never grants clearance by itself. A separate record in `config/license-review-approvals.json` must be keyed by `owner/repository@40-character-revision#app-subdirectory` and contain `license_evidence_sha256`, `dependency_report_sha256`, `dependency_review: "passed"`, `asset_review: "passed"`, `obligations_review: "passed"`, `reviewer`, and `reviewed_at`. Both hashes must match the generated evidence files for that exact trial. Any source revision or evidence change invalidates the record. The reviewer must inspect the original license terms and all applicable dependencies/assets before recording approval. Only then can the audit set `publication_allowed=true`.

## Known evidence

Solitaire's MIT notice was previously confirmed at its pinned revision. Jetpack had no license file and its repository license endpoint returned 404. These observations are not generalized to other revisions or applications.
