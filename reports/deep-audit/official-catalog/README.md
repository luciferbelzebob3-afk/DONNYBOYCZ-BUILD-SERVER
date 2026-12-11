# Deep audit — official Flipper Application Catalog

**Status: INCOMPLETE. This is not a legal clearance and must not be used to authorize bulk translation or redistribution.**

## Scope and reproducibility

- Catalog: https://github.com/flipperdevices/flipper-application-catalog
- Catalog revision used for verified evidence: `40bb074ceff19981ebf0936eb751c43b101224a7`
- Existing baseline: PR #2, branch `work/audit-official-catalog`
- New work branch: `work/deep-audit-official-catalog`
- 95 inherited Code Search entries retained as candidate index only.
- Exactly 1 catalog manifest fetched in this pass; 1 upstream app commit partially reviewed.
- A complete recursive tree listing was not obtained. Therefore the actual catalog manifest count is **unknown**; 95 is not asserted as complete.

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

1. Obtain the complete recursive Git tree for the catalog revision and enumerate every `applications/**/manifest.yml` path. Do not rely on Code Search.
2. Fetch every raw manifest and record the full origin, commit SHA and subdirectory.
3. Audit every source repository at its exact pinned commit, including LICENSE, LICENCE, COPYING, NOTICE, file headers and nested directories.
4. Inspect dependency manifests, submodules, vendored code and SDK/build dependencies.
5. Inventory all icons, images, screenshots, animations, fonts, audio and binary assets with provenance and rights.
6. Determine translation and redistribution permissions separately per app and per asset.
7. Update unknown values only when supported by revision-pinned evidence.

## Files

- `apps.json` — candidate index with verified/unknown status.
- `license-report.json` — separate app license and permission conclusions.
- `dependencies.json` — dependency, submodule and vendored-code status.
- `asset-audit.json` — asset inventory and provenance status.
- `translation-candidates.json` — translation candidates separate from redistribution.
- `README.md` — methodology, evidence and limitations.

## Safety of this audit

No builds, tests, GitHub Actions, merges, firmware changes, or application forks were performed. Original audit files were not modified.
