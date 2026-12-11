# Centrální validace paralelních auditů

## Účel a rozsah

Tento modul sjednocuje datový formát a kontrolní pravidla pro výsledky tří nezávislých auditů. Neprovádí audit katalogů, neuděluje licence a nenahrazuje lidské posouzení licenčních podmínek.

Vstupy:
1. Official Flipper Application Catalog.
2. xMasterX All The Plugins.
3. RogueMaster, Momentum a Good FAPs.

Každý audit předá samostatný JSON dokument podle `schemas/parallel-audit.schema.json`. Obálka dokumentu obsahuje zdroj auditu, čas vytvoření, výchozí repozitář/větev/commit a pole `applications`. Každý záznam aplikace navíc nese vlastní zdroj a přesnou revizi.

## Identita a slučování

Jednoznačný klíč aplikace je trojice:

`source_repository + source_commit + app_path`

- Stejná cesta na různých commitech je jiná revize a nesmí se sloučit do jednoho licenčního rozhodnutí.
- Stejná identita ve více výstupech je duplicita. Validátor ji označí jako chybu; nesmí automaticky vybrat „nejpříznivější“ výsledek.
- Rozdílné záznamy stejné identity musí být ručně porovnány. Zachovejte původní `audit_source` a metadata všech vstupů.
- Při centrálním sloučení se nejprve validují všechny tři dokumenty samostatně, následně se vytvoří společný seznam aplikací. Konflikty stavů a důkazů se řeší ručně a zaznamenají do `review_notes`; žádný audit nesmí přepsat důkazy jiného auditu.

## Překlad není distribuce

`TRANSLATION_ALLOWED` vyžaduje známou aplikacní licenci přijatou centrální `license_policy.py`, doložené oprávnění k úpravám v `license_evidence.modification_permission=true`, přesný 40znakový commit zdrojového repozitáře, vyřešenou cestu aplikace a URL licenčního důkazu nebo hash licenčního souboru. Neznámá či politikou blokovaná licence, chybějící původ nebo placeholder `UPSTREAM_PATH_UNRESOLVED/*` znamenají chybu validace. Samotná existence SPDX identifikátoru ani licence kořenového repozitáře nestačí.

`TRANSLATION_REVIEW_REQUIRED` znamená, že je možné pokračovat v technickém přezkumu, ale oprávnění není dostatečně doloženo. `TRANSLATION_BLOCKED` se používá při doložené překážce nebo zákazu. Validátor neodvozuje oprávnění k úpravám pouze z názvu licence.

## Distribuce

`REDISTRIBUTION_REVIEW_REQUIRED` je výchozí stav, pokud podklady ještě nejsou úplné. `REDISTRIBUTION_BLOCKED` se používá při doložené překážce nebo zákazu. `REDISTRIBUTION_ALLOWED` je možné použít pouze při splnění všech kontrol:
- licence konkrétní aplikace a přesná revize jsou doložené;
- schválení je svázáno s `source_repository`, `source_commit` a `app_path`;
- jsou prověřené povinnosti zachování copyrightu, NOTICE, zpřístupnění zdrojového kódu a kompatibilita licencí;
- závislosti mají známé licence a jejich podmínky jsou posouzené;
- assety mají doložený původ a licence;
- revizně vázané schválení potvrzuje `dependency_review`, `asset_review` a `obligations_review` jako `passed`.

Stávající `scripts/license_policy.py` zůstává autoritativní pro seznam a klasifikaci SPDX licencí. Centrální validátor ji doplňuje, nepřepisuje. Neznámé nebo nepodporované licence nelze povolit automaticky.

## Spuštění

Z kořene repozitáře:

```bash
python scripts/parallel_audit_validator.py path/to/audit-result.json
python scripts/parallel_audit_validator.py path/to/audit-result.json --report validation-report.json
python -m unittest discover -s tests
```

Validátor používá JSON Schema 2020-12, pokud je dostupný balíček `jsonschema`. Bez něj provede základní kontroly povinných polí; pro úplnou strukturální validaci doporučujeme nainstalovat `jsonschema`.

Výstup obsahuje `valid`, seznam `errors`, seznam `warnings` a souhrnné počty. Chybový návratový kód je 1.

## Typické chyby a varování

| Kód | Význam |
|---|---|
| `JSON_SYNTAX` | Vstup není validní JSON. |
| `SCHEMA_INVALID` | Dokument neodpovídá JSON Schema. |
| `DUPLICATE_APP` | Duplicitní zdroj + commit + cesta aplikace. |
| `LICENSE_MISSING` | Chybí licence aplikace. |
| `PROVENANCE_INCOMPLETE` | Chybí ověřitelný původ nebo přesná revize. |
| `TRANSLATION_PERMISSION_MISSING` | Překlad je povolen bez doloženého oprávnění k úpravám. |
| `TRANSLATION_LICENSE_POLICY_BLOCKED` | Licence je neznámá nebo blokovaná centrální politikou. |
| `TRANSLATION_LICENSE_POLICY_UNAVAILABLE` | Centrální licenční politika není dostupná. |
| `TRANSLATION_PROVENANCE_INCOMPLETE` | Překladu chybí přesný původ, cesta aplikace nebo licenční důkaz. |
| `DISTRIBUTION_OBLIGATIONS_INCOMPLETE` | Nejsou potvrzené povinnosti copyright/NOTICE/source/kompatibility. |
| `REVISION_APPROVAL_MISSING` | Chybí schválení pro přesnou revizi. |
| `REVISION_APPROVAL_MISMATCH` | Schválení patří jiné revizi nebo cestě. |
| `DEPENDENCY_LICENSE_MISSING` | Závislost nemá doloženou licenci. |
| `ASSET_PROVENANCE_INCOMPLETE` | Asset nemá doložený původ nebo licenci. |
| `LICENSE_POLICY_CONFLICT` | Stav distribuce odporuje centrální politice SPDX. |

## Limity

- Validátor ověřuje strukturu a konzistenci předaných tvrzení; sám nestahuje zdrojové repozitáře ani neověřuje pravost URL, hashů nebo licenčních textů.
- Kontrola závislostí a assetů je závislá na úplnosti dat dodaných auditem. Prázdné pole není důkazem, že žádné závislosti/assety neexistují.
- SPDX klasifikace vychází ze stávajícího projektu `license-policy.json`; nepokrývá automaticky všechny licence ani jejich kombinace.
- Neprovádí právní výklad, analýzu kompatibility na úrovni právního stanoviska ani automatické schválení.
- Varování znamená neúplné podklady; nesmí být interpretováno jako povolení k překladu či distribuci.
