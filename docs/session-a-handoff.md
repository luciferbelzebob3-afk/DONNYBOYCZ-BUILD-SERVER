# Session A handoff
Implementation A1–A7 prepared on work/translation-quality. No live validation or workflow execution authorized.
Run: python3 -m pip install -r translator/requirements.txt
Then: python3 -m unittest discover -s tests -v
Manual workflows after review/merge: font-metrics, dual-model-tests, translation-tests.
Production integration: coordinate with B before editing catalog-build.yml and translate.yml. Pass --font-metrics and --layout-budgets to automatic.py only with real revision-matched evidence. Layout entries now require source_sha256 (whole source file digest), path, start, source, font, max_pixels, review_reference. Synthetic test metrics are not production evidence.
Remaining blockers: native font extraction untested; no reviewed app geometry database; model weights unpinned; no complete semantic detector; dynamic width, assets and complex dataflow unresolved; no real end-to-end FAP test. Publication must stay blocked. Do not merge automatically.
