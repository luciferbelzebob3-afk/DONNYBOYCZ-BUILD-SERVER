# Normalizace paralelních auditů

Skript `scripts/parallel_audit_normalizer.py` převádí tři výstupní formáty sessions do společného formátu definovaného v `schemas/parallel-audit.schema.json`.

## Vstupy

- Oficiální katalog: `reports/parallel-audit/official-catalog/apps.json`
- xMasterX: `reports/parallel-audit/xmasterx/apps.json`
- Komunitní zdroje: `reports/parallel-audit/community/apps.json`

## Použití

Skript se spouští nad lokálními kopiemi vstupních JSON souborů:

```bash
python scripts/parallel_audit_normalizer.py \
  --official reports/parallel-audit/official-catalog/apps.json \
  --xmasterx reports/parallel-audit/xmasterx/apps.json \
  --community reports/parallel-audit/community/apps.json \
  --output-dir reports/parallel-audit/normalized
```

Vytvoří:
- `official.normalized.json`
- `xmasterx.normalized.json`
- `community.normalized.json`
- `normalization-report.json`

Každý výstup je samostatný dokument, protože jednotlivé zdroje mají vlastní auditní revizi. Komunitní dokument může obsahovat více repozitářů; skutečný původ je proto uložen u každé aplikace. Datum-only vstupy se převádějí na ISO 8601 datum a čas (`T00:00:00Z`), aby odpovídaly schématu. Původní metadata auditu (počty, omezení, zdrojové revize a seznam duplicit) se zachovávají v `source_metadata`.

## Bezpečnost a zachování dat

- Původní záznam každé aplikace je beze změny zachován v `source_record`.
- Neznámé údaje zůstávají `null`; skript nevymýšlí autory, upstream URL, commity, licence ani práva k assetům.
- Přítomnost souboru LICENSE se nepovažuje za ověření jeho obsahu.
- Licence kořenového repozitáře se nepřenáší automaticky na aplikace. Deklarované závislosti, vendored knihovny a submoduly se evidují odděleně bez domýšlení jejich licencí. Zjištěné cesty k souborům LICENSE se ukládají do `license_evidence.unhashed_license_paths`; nepřevádějí se na hashované důkazy, dokud hash skutečně není k dispozici.
- Stavy `TRANSLATION_ALLOWED` a `REDISTRIBUTION_ALLOWED` se nikdy nevytvářejí na základě odhadu. Zachovají se jen tehdy, pokud je explicitně obsahuje vstup; současné auditní vstupy mají stavy REVIEW_REQUIRED.
- U oficiálního katalogu se cesta manifestu ukládá odděleně do `catalog_manifest_path`. Pokud cesta upstream zdrojového kódu není známa, `app_path` dostane výslovný placeholder `UPSTREAM_PATH_UNRESOLVED/<app_id>`.
- `source_commit` a `source_repository` u aplikace označují skutečný repozitář a revizi zdrojové aplikace, pokud je audit doložil. Obálka dokumentu označuje revizi auditního výstupu v build-server repozitáři.

## Omezení

Tento nástroj je pouze strukturální adaptér. Nečte upstream LICENSE soubory, neověřuje jejich pravost, neskenuje závislosti a neposkytuje právní posouzení. Výsledky je nutné následně zkontrolovat centrálním validátorem a individuálním licenčním auditem.

**Nespouštěli jsme skript ani testy.** Před prvním během je nutné provést kontrolu syntaxe a následně validovat všechny tři výstupy.
