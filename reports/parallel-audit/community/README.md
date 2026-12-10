# Community firmware app audit

Audit snapshot: 2026-12-10. Base branch: `work/license-audit-hardening`. Audit branch: `work/audit-community-firmware-apps`.

## Sources and pinned commits

| Source | Ref | Commit | Inventory |
|---|---|---|---:|
| RogueMaster firmware external apps | `420` | `ec2b231fadf95696bfa69bac0fc4651351421717` | 991 external app manifests |
| Momentum Apps (firmware submodule) | `dev` | `55a446b1b01bf2a2f98161d704e62cc47075ad30` | 243 app manifests |
| Official Good FAPs | `dev` | `6b838dc6ac03a6675048957063a35a7ed4f41f20` | 15 app manifests |

Momentum Firmware default branch is `dev`, commit `d3f89dfe2ef6b01839201598e9be1590cba80322`; its `applications/external` submodule is pinned to Momentum-Apps commit above. RogueMaster default branch is `420`. Good FAPs default branch is `dev`.

## Findings

- Root licenses for RogueMaster, Momentum Firmware and Good FAPs are GPL-3.0. This is not treated as blanket permission for every bundled app or asset.
- RogueMaster inventory found 991 external application manifests; 703 app folders contain a license-like file. The exact terms and scope still need content-level verification.
- Momentum Apps documents a git-subtree workflow: third-party app sources are imported from original developer repositories and locally modified. Each `.gitsubtree` file is a provenance lead, not a license grant.
- Good FAPs contains 15 standalone apps and a game-engine submodule. Its README identifies the Flipper Application Catalog as the distribution catalog.
- Duplicate name groups: 205. Duplicates are retained in the inventory; compare exact upstream history and per-project patches before choosing a preferred source.

## Status policy

No application is marked translation- or redistribution-approved until app-specific license, origin, dependencies, and asset rights are verified. The current conservative status is `TRANSLATION_REVIEW_REQUIRED` and `REDISTRIBUTION_REVIEW_REQUIRED`.

## Compatibility

FAP projects are candidates for the DONNY BOY CZ external-app pipeline, subject to target firmware SDK/API, manifest fields, hardware requirements, and build compatibility. Firmware-core apps and system services are not independent FAP imports and must not be copied as ordinary catalog packages. No build was run.

## Output files

- `apps.json`: per-app inventory, source commit, manifest blob SHA, duplicate groups.
- `license-report.json`: root licenses, app-local license evidence, conservative statuses.
- `translation-candidates.json`: expected translation surfaces and pending extraction blockers.
- `dependencies.json`: submodules and dependency/provenance notes.
- `asset-audit.json`: image/audio inventory and rights-review policy.

## Scope and limitations

This is a repository-tree inventory with app manifest, file-presence, submodule and asset metadata. It is not a completed legal opinion or a line-by-line translation extraction. Upstream `.gitsubtree` pointers and each license body still require individual resolution before any app is automatically translated or redistributed. No firmware changes, builds, Actions, releases or merges were performed.
