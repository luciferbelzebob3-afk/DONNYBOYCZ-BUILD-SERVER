# xMasterX catalog audit — structural inventory

- Source: https://github.com/xMasterX/all-the-plugins
- Branch: `dev`
- Audited commit: `c6bb57f874a2f871209beea0382b765702f44ffe`
- Complete recursive Git tree: 15497 entries; not truncated.
- Applications discovered by `application.fam`: 390
  - `apps_source_code`: 64
  - `base_pack`: 75
  - `non_catalog_apps`: 251
- Source-like files inventoried: 9190
- Asset files inventoried: 3125
- Applications with an app-root license file: 260
- Applications without an app-root license file: 130
- Git submodules: 6

## Important licensing rule

The repository root reports GPL-3.0. That declaration is recorded only as repository-level evidence. It is **not inherited automatically** by every app, third-party library, image, icon, animation, sound or other asset. A per-app license file is evidence that must itself be read and interpreted; its mere existence does not establish an SPDX identifier. Missing or ambiguous evidence remains `REVIEW_REQUIRED`.

## Current audit status

This commit contains a reproducible structural inventory based on the complete recursive source tree. It is **not a completed legal/content audit**: individual `application.fam`, README files, license texts, upstream repositories, source strings and asset provenance were not all fetched and interpreted in this pass. Therefore all 389 apps remain `TRANSLATION_REVIEW_REQUIRED` and `REDISTRIBUTION_REVIEW_REQUIRED`. No source apps were modified or translated; no builds or Actions were run.

## Files

- `apps.json`: per-app source paths, manifest path, license evidence pointers, source and asset inventories.
- `license-report.json`: app-level license review register and submodule inventory.
- `translation-candidates.json`: source-file candidates only; no strings have been extracted or translated.
- `dependencies.json`: vendored dependency directories and Git submodules.

## Submodules

- `base_pack/filter-scout` @ `e536e27449d64dd53018c0ff705cb38a9b83d16f`
- `base_pack/flipper-dallas-tester` @ `4e5efb3aba12f2ac499dfb9ad03a4dc6c27e3ec6`
- `base_pack/multi_fuzzer` @ `4a91b5be7bf72f52e76404750bb9c992887e1849`
- `base_pack/subbrute` @ `f05b7d0368d34ba2c154a34d930f99345a9c7e18`
- `base_pack/super-sniffer-card` @ `14bb1ca1a99fdbc87b6f4593f738fca530be4ee4`
- `base_pack/varta` @ `1c4f32d046a71f2a9b714a3eb8fcffc136faa3c4`

## Required next pass

1. Read every app's `application.fam` and README to extract author and upstream URL.
2. Read every app-level license and identify SPDX terms; follow origin links to upstream repositories and pin origin commits.
3. Inspect nested libraries, nested license files, submodules and asset-specific licenses.
4. Extract UI string candidates only after translation permission is established.
5. Check DONNY BOY SDK/API compatibility against its pinned firmware target.
6. Assign allowed/blocked states only after evidence supports them.
