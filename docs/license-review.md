# License review and redistribution gates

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
- `additional_notice`: remains blocked pending review of additional attribution and notice conditions.
- `source`: remains blocked pending review of reciprocal/source-disclosure obligations.
- Missing, unknown, deprecated, or unlisted identifiers remain blocked; they are never guessed from repository names or README text.
- A repository-level license is not automatically treated as proof that every nested app, dependency, font, image, firmware asset, submodule, or generated file has the same license.

The current static include scan is not a complete SBOM and does not establish binary linkage or asset provenance. Therefore it never sets `publication_allowed=true`. That requires a separate explicit review record bound to the exact source revision and evidence hashes.

## Known evidence

Solitaire's MIT notice was previously confirmed at its pinned revision. Jetpack had no license file and its repository license endpoint returned 404. These observations are not generalized to other revisions or applications.
