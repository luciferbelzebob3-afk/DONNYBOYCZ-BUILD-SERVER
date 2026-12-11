# Deep audit — official Flipper Application Catalog

**Status: INCOMPLETE. This is not a legal clearance and must not be used to authorize bulk translation or redistribution.**

## Scope and reproducibility

- Catalog: https://github.com/flipperdevices/flipper-application-catalog
- Catalog revision used for verified evidence: `40bb074ceff19981ebf0936eb751c43b101224a7`
- Existing baseline: PR #2, branch `work/audit-official-catalog`
- New work branch: `work/deep-audit-official-catalog`
- 95 inherited Code Search entries retained as a legacy candidate subset, not the complete catalog inventory.
- Complete recursive Git tree obtained at the pinned revision: 1,513 entries, `truncated: false`.
- Exactly **577** `applications/**/manifest.yml` paths enumerated with their Git blob SHAs.
- Category totals: Bluetooth 19, GPIO 131, Games 133, Infrared 32, Media 26, NFC 44, RFID 7, Sub-GHz 29, Tools 130, USB 24, iButton 2.
- Manifest contents fetched and source origin/commit/subdirectory resolved for **60** apps; remaining **517** manifest contents have not yet been fetched. Root LICENSE checks remain at 11 apps.

## Verified manifest semantics

The catalog README states that it stores manifests and build metadata, not app source. The manifest schema states that `sourcecode.location.origin` and `commit_sha` identify the source repository and pinned revision; optional `subdir` identifies the app directory. Evidence:
- Catalog README blob: `934527c7dde9568393d4c39847cebd8e83948b72`
- Manifest documentation blob: `721881dee3d653d6f4385fa5fc7dc7d63d38d5c2`

## Application examined: HAM

- Catalog manifest: `applications/USB/ham/manifest.yml`
- Catalog manifest blob: `25222b66e6d3f6d737d8778408217a7418b2a3d1`
- Upstream: https://github.com/lumen-rot/flipper-ham
- Pinned revision: `041be3d1dd4edd310d5165b5515ef8ef368884ba`
- App subdirectory: `ham`
- License: MIT, root `LICENSE`, blob `c203949c0defb5b6094895628da0ec88e0c3514b`
- `ham/application.fam` blob: `54ca16936862de5b28e12dc6978299bfb0fd8708`
- `ham/ham.c` blob: `72fc8934deb1f7f3b7b75ef893f884513903907c`
- `ham/icons/ham.png` blob: `c00bf553c911d5d586a60eb4fac804293a477636`

MIT permits translation/modification and redistribution of covered software subject to its notice conditions. Translation of source strings is therefore a candidate for approval. Complete package redistribution remains review-required because icon and screenshot provenance/rights were not independently cleared. README references uFBT and a matching firmware SDK; these build dependencies were not independently license-audited. No build or test was run.

## Evidence and hash interpretation

The hashes in these reports are Git blob SHAs returned by GitHub, not SHA-256 checksums. Every evidence record includes the pinned revision and repository path where available. Missing-path responses are not proof that equivalent notices or third-party licenses do not exist elsewhere.

## Required unresolved work

1. Fetch the remaining 566 manifest blobs and record full origin, commit SHA and subdirectory.
2. Audit each of the 577 source repositories/revisions, including LICENSE, LICENCE, COPYING, NOTICE, file headers and nested directories.
3. Inspect dependency manifests, submodules, vendored code and SDK/build dependencies.
4. Inventory all icons, images, screenshots, animations, fonts, audio and binary assets with provenance and rights.
5. Determine translation and redistribution permissions separately per app and per asset.
6. Update unknown values only when supported by revision-pinned evidence.

## Files

- `apps.json` — candidate index with verified/unknown status.
- `license-report.json` — separate app license and permission conclusions.
- `dependencies.json` — dependency, submodule and vendored-code status.
- `asset-audit.json` — asset inventory and provenance status.
- `translation-candidates.json` — translation candidates separate from redistribution.
- `README.md` — methodology, evidence and limitations.

## Safety of this audit

No builds, tests, GitHub Actions, merges, firmware changes, or application forks were performed. Original audit files were not modified.


## Supplemental evidence pass (2026-12-11)

At the same pinned catalog revision, 11 upstream root LICENSE files have been checked. Separately, a complete recursive Git tree scan established that the catalog contains **577 manifest paths**; all 577 paths and blob SHAs are recorded in `apps.json`. The contents and source origin/commit/subdirectory metadata of 60 manifests have now been fetched; 517 manifest contents remain pending. The additional 49 fetched manifests have not yet had their upstream license texts audited.

### Additional source-license findings

| App ID | Pinned upstream commit | Root LICENSE result |
|---|---|---|
| dfc | `c0fc24e66d843f6f7706ec544c61774cf764efb0` | AGPL-3.0-only |
| seos | `790612c25288e754802adb749db1b93807d37a77` | AGPL-3.0 |
| fcom | `36fd7080ba98871b50ae6925feb50826dd8d3c7f` | GPL-3.0 |
| atm | `ef2250c528edeecd3b92643017a3d81ca0fb3403` | MIT |
| mfkey | `223db798266e8fcd1eedf772ecee675bf4db2f2c` | GPL-3.0 at repository root; app is in `mfkey/` |
| weebo | `c22ef9edd1452ddf96dbd607849d72706094c472` | GPL-3.0 |
| emrtd | `6790427cc4ee5e86fadab9914a3d19362c20306b` | MIT |
| pod | `bc7fadc8abd9431216324ed5af806bcc479ea8f1` | MIT |
| passy | `84820206d440499d4c4cdd40a95aa2f51f2993f2` | GPL-3.0 |
| ublox | `1f47a5a8badd74a1d079eb7f0d1b10fb701e5fac` | GPL-3.0 |

Blob SHAs and pinned source URLs are recorded in `apps.json` and `license-report.json`. These results identify repository-level license texts only; file headers, nested notices, dependencies and asset-specific rights remain open unless separately evidenced.

### DFC dependency and asset evidence

At the DFC pinned commit, `THIRD_PARTY_NOTICES.md` (blob `516c3294e6db4f8074d2809d987f92284cb125c9`) explicitly records:
- DFC application code as AGPL-3.0-only;
- `lib/core` (dfc-core) and `lib/tiny-crypto-c` as GPL-2.0-or-later;
- µnit as MIT, test-only and not linked into the FAP;
- Flipper SDK/firmware APIs under GPLv3, with individual components potentially carrying different terms;
- five named inherited Flipper firmware image assets under GPLv3, with upstream origins listed in `asset-audit.json`.

The DFC `.gitmodules` blob is `2495b5da4fc9e76f9ad99d27167eb5feaf4cabdb`. It identifies the two submodule URLs. Their exact gitlink commit IDs were not extracted in this pass; nested LICENSE paths queried through the parent repository are not available as ordinary files. The submodule commit pins and their license texts therefore remain to be verified directly in each dependency repository.

### Catalog policy versus license

The catalog's pinned `documentation/Contributing.md` (blob `82938cb8803cf9e0c16ff76c68538918497c4f7a`) requires submitted apps to use an Open Source License permitting the catalog infrastructure to build and distribute the app in binary form. That is a catalog admission requirement, **not** a blanket license grant from the catalog to third-party apps, dependencies or assets.

At the same catalog revision, root `LICENSE`, `LICENCE`, `COPYING` and `NOTICE` were not found. This does not mean the catalog or its contents are public domain; no catalog-wide license permission is inferred. The catalog README blob is `934527c7dde9568393d4c39847cebd8e83948b72` and its manifest specification blob is `721881dee3d653d6f4385fa5fc7dc7d63d38d5c2`.

### Updated counts

- 577 exact manifest paths inventoried from a complete, non-truncated recursive Git tree.
- 95 legacy Code Search candidate records retained as a subset/index, not the catalog total.
- 60 exact manifest contents fetched; 517 remain pending.
- 11 upstream root LICENSE files checked at pinned commits.
- 1 app (HAM) has source-text translation permission identified under MIT; 10 additional apps are translation candidates subject to license conditions. This does not clear their complete packages or assets.
- 1 dependency-notice/submodule/asset-provenance review performed in depth (DFC).
- 0 applications fully cleared for complete-package redistribution.
- All 577 catalog entries remain subject to complete per-app source/dependency/asset review; the 95 legacy candidate records remain unresolved in the current detailed audit tables.

No builds, tests, GitHub Actions, merges or changes to the original audit files were made.


## Complete recursive inventory update (2026-12-11)

The Git Trees API returned the full recursive tree for catalog commit `40bb074ceff19981ebf0936eb751c43b101224a7` with `truncated: false` and 1,513 entries. A path filter for `applications/**/manifest.yml` found exactly **577** manifests (no `manifest.yaml` files). The complete path + Git blob SHA inventory, with an explicit fetched/not-fetched marker for each manifest, is embedded in `apps.json`. Exactly 60 manifest contents have been fetched and their source origin/commit/subdirectory metadata recorded; 517 remain not fetched. Only 11 upstream root LICENSE files have been checked. This closes the inventory-count uncertainty, but does not constitute a 577-app license or rights audit.
