# Official Flipper Application Catalog — audit (partial)

**Status: INCOMPLETE / NOT A LEGAL CLEARANCE.**

- Catalog: https://github.com/flipperdevices/flipper-application-catalog
- Observed catalog commit: `40bb074ceff19981ebf0936eb751c43b101224a7`
- Scope captured: 95 manifest paths returned by GitHub code search for `sourcecode`.
- Source URL present in excerpt: 94; commit SHA present: 91; explicit author in excerpt: 2.
- Verified SPDX licenses: 0. Translation/distribution permissions cleared: 0.

## Important legal distinction

The catalog repository contains app manifests and links to external source repositories; it does not host app source code. Inclusion in the catalog and any license applying to the catalog repository do **not** grant rights to modify, translate, bundle, or redistribute the referenced app. Each source repository must be checked at the exact manifest commit, including LICENSE/COPYING/NOTICE, per-file headers, third-party libraries, fonts, icons, images, sounds, and submodules.

## Status assignment

All indexed entries are conservatively marked `TRANSLATION_REVIEW_REQUIRED` and `REDISTRIBUTION_REVIEW_REQUIRED`. No app is marked allowed or blocked without source-level evidence. This avoids conflating permission to translate with permission to redistribute.

## Repository structure (verified from catalog README)

- `applications/`: category/app-id/manifest.yml entries
- `documentation/`: manifest schema, contribution guide, build and architecture docs
- `tools/`: validation and bundling automation
- `.github/`: workflows
- `example/`: example manifest

The manifest schema identifies `sourcecode.location.origin`, a pinned `commit_sha`, optional `subdir`, metadata, screenshots, changelog and description. Source repositories must be public and GitHub-hosted for catalog submissions.

## Audit limitations / required continuation

1. This is a search-index inventory, **not** a complete recursive tree listing. Search may omit files and returned snippets do not contain every manifest field.
2. Fetch every raw manifest and record the full manifest name, author, source URL, pinned commit, and subdirectory.
3. For each distinct source repository, inspect its exact pinned commit for license files and all per-file notices. For monorepos, audit the app subdirectory and shared root license separately.
4. Inspect dependency declarations, git submodules, vendored code, asset directories and asset-specific licenses.
5. Inspect UI strings/resources to determine whether translation can be performed without altering code under incompatible terms.
6. Determine redistribution independently, including binary packaging and modified source redistribution obligations.
7. Replace conservative REVIEW_REQUIRED statuses only when the evidence is linked and sufficient.

## Files

- `apps.json`: indexed manifest candidates and structured audit fields.
- `license-report.json`: conservative licensing outcomes and evidence slots.
- `translation-candidates.json`: entries requiring review before translation/distribution.

No builds, GitHub Actions, publication, firmware changes, or application forks were performed.
