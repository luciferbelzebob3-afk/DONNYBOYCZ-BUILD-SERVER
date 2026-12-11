# Integrační stav paralelních auditů

Kontrola provedena: 2026-12-10  
Integrační větev: `work/integration-normalizer` (PR #7)  
Základní větev auditů: `work/license-audit-hardening`

## Rozhodnutí

**Původní auditní JSON formáty nejsou navzájem kompatibilní.** Pro jejich převod byl připraven konzervativní normalizátor v `scripts/parallel_audit_normalizer.py` a rozšířeno schéma Session 4. Převod zatím nebyl spuštěn; nevznikl tedy sjednocený datový katalog ani validovaný výstup. Normalizátor zachovává původní záznamy a metadata a nedoplňuje chybějící důkazy.

Všechny tři zdrojové audity správně ponechávají všechny aplikace ve stavech `TRANSLATION_REVIEW_REQUIRED` a `REDISTRIBUTION_REVIEW_REQUIRED` (u xMasterX jsou stavy vnořené pod `translation.status` a `distribution.status`). Žádná aplikace není v těchto inventurách schválena k překladu ani distribuci.

## Ověřené vstupy

| Audit | PR / větev | Head commit | Záznamy | Stav |
|---|---|---|---:|---|
| Oficiální katalog | [PR #2](https://github.com/luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER/pull/2) / `work/audit-official-catalog` | `3196d24dcf11eaae05b24d2c44f74087ad10dda8` | 95 | Neúplný index Code Search |
| xMasterX | [PR #3](https://github.com/luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER/pull/3) / `work/audit-xmasterx-catalog` | `8c3fec437b4fa497aaa01345705cb87e68382b1c` | 390 | Úplná inventura stromu, ne obsahový audit |
| Komunitní zdroje | [PR #6](https://github.com/luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER/pull/6) / `work/audit-community-firmware-apps` | `b1c395dcaff46add1cda150a6325c97c9640e8c8` | 1 249 | Inventura manifestů, ne obsahový audit |
| Validátor | [PR #5](https://github.com/luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER/pull/5) / `work/audit-central-validator` | `f12ef351e5c6e8b59599e8de075af75ab361981b` | — | Schéma a kontrolní logika |

### 1. Oficiální katalog

Soubor `reports/parallel-audit/official-catalog/apps.json` obsahuje 95 záznamů, ale sám výslovně označuje rozsah jako `INCOMPLETE`. Je založený na výsledcích GitHub Code Search, ne na úplném rekurzivním stromu. Ověřená SPDX licence: 0. U 4 záznamů chybí commit SHA a u 1 záznamu source URL. Licence, závislosti, submoduly a práva k assetům nebyly auditovány.

### 2. xMasterX

Inventura `xMasterX/all-the-plugins` na commitu `c6bb57f874a2f871209beea0382b765702f44ffe` obsahuje 390 aplikací, 9 190 zdrojových souborů, 3 125 assetů a 6 submodulů. Souborová licence aplikace je evidována u 260 záznamů; její samotná přítomnost ale neznamená, že byl přečten a vyhodnocen obsah. Všech 390 záznamů má stav překladu i distribuce `REVIEW_REQUIRED`. Upstream URL nebylo vyplněno u žádného záznamu. README uvádí 389 aplikací jako čekajících na review, což je rozpor s 390 záznamy v JSON; před dalším krokem opravit souhrnný údaj.

### 3. Komunitní zdroje

Celkem 1 249 záznamů:
- RogueMaster: 991 aplikací.
- Momentum-Apps: 243 aplikací.
- Good FAPs: 15 aplikací.

Všech 1 249 záznamů má `UNVERIFIED_CONTENT` pro licenční obsah. Upstream původ není identifikován u 1 011 záznamů; u 238 je pouze deklarován přes `.gitsubtree` a dosud nevyřešen. Je evidováno 205 skupin duplicit podle názvu. Tyto skupiny nejsou důkazem shodného kódu ani totožných licencí.

Poznámka k rozsahu: audit skutečně čerpá 243 aplikací z repozitáře `Next-Flip/Momentum-Apps`, tedy z aplikací připojených jako submodul Momentum Firmware, nikoli přímo z kořene repozitáře Momentum Firmware. Firmware commit a submodule commit jsou v reportu uvedeny odděleně.

## Nekompatibilita datových formátů

Validátor Session 4 vyžaduje obálku s `schema_version: 1`, `audit_source`, `audit_generated_at`, `source_repository`, `source_branch`, `source_commit` a `applications`. Vyžaduje také u každé aplikace pole jako `source_repository`, `source_branch`, `source_commit`, `upstream_url`, `author`, `app_path`, `license_spdx`, `license_evidence`, `dependencies`, `assets`, `translation_status` a `redistribution_status`.

Aktuální vstupy se liší a převodní adaptér je mapuje následovně:
- Oficiální katalog: `schema_version: "1.0"`, `catalog_repository`, `catalog_ref`, `catalog_commit_observed`; aplikace používají `original_url`, `commit_sha`, `manifest_path`, `spdx_license`.
- xMasterX: `schema_version: "1.0.0"`, `source`; aplikace používají `source_path`, `license`, `translation.status`, `distribution.status`.
- Komunitní: `schema_version: "1.0"`, `sources`; aplikace používají vnořené `source.repository`, `source.commit_sha`, `source.path`, `license_assessment`.

Normalizátor převádí tato pole do společné struktury. Neznámé údaje jsou povoleny jako `null`, originální záznam aplikace zůstává v `source_record` a metadata původního auditu v `source_metadata`. U oficiálního katalogu se `manifest_path` eviduje zvlášť jako `catalog_manifest_path`; není vydávána za cestu ke zdrojovému kódu upstream aplikace. Nalezené LICENSE cesty bez ověřeného hashe se ukládají jako `unhashed_license_paths`, nikoli jako hashovaný důkaz.

## Nálezy k validátoru Session 4

1. Schéma a validátor přijímají jen normalizovaný formát; neobsahují adaptér pro tři skutečné formáty auditů.
2. V `VALIDATION-RULES.json` je výchozí stav distribuce při neprokázání `REDISTRIBUTION_BLOCKED`, zatímco popisy katalogových auditů používají `REDISTRIBUTION_REVIEW_REQUIRED`. Je potřeba sjednotit význam těchto stavů.
3. Validátor upozorní na chybějící licenci a původ, ale obecně nevynucuje, aby každá aplikace s neúplným původem nebo neověřenými assety zůstala v `REVIEW_REQUIRED`. Pro distribuci má přísnější kontrolu, ale překladová brána vyžaduje hlavně `modification_permission=true`; před produkčním použitím doplnit explicitní kontroly rozsahu licence a původu.
4. README validátoru správně upozorňuje, že validátor neověřuje pravost URL, hashů ani licenčních textů a že prázdné pole není důkazem neexistence závislostí či assetů.
5. Testy Session 4 nebyly spuštěny. Tento integrační krok je také nespouštěl.

## Doporučený další postup

1. Zachovat tři původní auditní JSON soubory beze změny.
2. Doplnit převodní adaptéry, které budou převádět pouze skutečně doložená metadata; neznámé údaje musí zůstat `null` nebo explicitně `UNKNOWN` v poznámkách, nikoli být domýšleny.
3. Upravit JSON Schema tak, aby rozlišovalo zdrojovou obálku auditu a per-app původ. U smíšeného komunitního auditu nelze použít jediný repozitář jako zdroj všech aplikací.
4. Deduplikovat podle přesného `source_repository + source_commit + app_path`; duplicitní názvy zachovat jako kandidáty k porovnání.
5. Po převodu spustit validátor a testy až po výslovném svolení uživatele; do té doby pouze staticky kontrolovat obsah.
6. Teprve po individuálním auditu licencí, závislostí a assetů rozhodovat o překladu a redistribuci.

## Bezpečnostní stav

- Žádný z katalogových auditů nedává plošné povolení k překladu.
- Žádný z katalogových auditů nedává plošné povolení k distribuci.
- Žádný PR nebyl tímto integračním krokem mergován.
- Nebyly spuštěny buildy, testy ani GitHub Actions.
- Žádné zdrojové aplikace ani firmware nebyly změněny.

## Aktualizace statické kontroly – 2026-12-11

Na větvi `work/integration-normalizer` byla provedena další statická kontrola normalizátoru a návazného centrálního validátoru. Bez spuštění skriptů a testů byly upraveny tyto části:

- `scripts/parallel_audit_validator.py`: stav `TRANSLATION_ALLOWED` nyní vyžaduje oprávnění k úpravám, licenci přijatou centrální politikou, přesný zdrojový commit, vyřešenou cestu aplikace a licenční důkaz. Nepodporovaná licence a neúplný původ vyvolají chybu.
- `tests/test_parallel_audit_validator.py`: doplněny regresní případy pro nepodporovanou licenci a nerozřešenou cestu aplikace. Testy nebyly spuštěny.
- `reports/parallel-audit/VALIDATION-RULES.json`: zpřesněny podmínky překladové brány a výchozí stav distribuce sjednocen na `REDISTRIBUTION_REVIEW_REQUIRED`, dokud není audit dokončen.
- `reports/parallel-audit/VALIDATION-README.md`: zdokumentována zpřísněná překladová brána a nové validační chyby.
- `reports/parallel-audit/STATIC-REVIEW.md`: zaznamenány nálezy a rozsah statické kontroly.

Tato úprava nepředstavuje licenční schválení žádné aplikace. Původní tři inventury zůstaly beze změny. Normalizátor ani centrální validátor zatím nebyly spuštěny; všechny změny čekají na statické opětovné načtení a následné výslovné povolení testů.


## Aktualizace příjmu hloubkových auditů – 2026-12-11

Aktuální obsah tří hloubkových auditů byl znovu načten přímo z jejich větví. Navazující Draft PR: #8 (komunitní), #9 (oficiální katalog) a #10 (xMasterX). Všechny tři auditní větve navazují na odpovídající inventurní větve. Žádný z těchto PR nebyl mergován.

| Audit | Aktuální doložený rozsah | Otevřené body |
|---|---|---|
| Oficiální katalog, PR #9 | 577 manifestových cest identifikováno ve stromu; 60 manifestů obsahově načteno; 11 upstream root LICENSE textů ověřeno; 1 omezený případ překladu pouze MIT-covered source text | 517 manifestů dosud obsahově nenačteno; 95 původních Code Search kandidátů není úplný inventář; žádná kompletní redistribuce schválena |
| xMasterX, PR #10 | 390 aplikací; 160 manifestů načteno; 80 app-root licenčních textů přečteno; 63 manifest URL míří na konkrétní projektový repozitář; 16 zdrojových souborů načteno; 161 záznamů závislostí včetně samostatného pluginu pocsag_pager_send; 6 submodulů má ověřený licenční text | 0/390 má potvrzený úplný rozsah licence; 0/390 schváleno k překladu nebo redistribuci; detailní dependency review a asset rights zůstávají otevřené |
| Komunitní zdroje, PR #8 | 1 249 aplikací; všech 238 kořenových .gitsubtree manifestů načteno; 16 vnořených manifestů obsahově načteno; 40 deklarací upstreamu podrobně parsováno | 1 011 upstreamů neidentifikováno; 238 deklarací bez přesné upstream shody; 0 přesných obsahových korespondencí a 0 individuálně ověřených licencí |

### Důležitá interpretace

- Oficiální katalog: TRANSLATION_ALLOWED_SOURCE_TEXT_ONLY u HAM je omezené oprávnění pro MIT-covered zdrojový text, nikoli schválení assetů ani redistribuce celého balíčku. Počet kompletně schválených aplikací zůstává 0.
- xMasterX: počty 160 manifestů a 80 licenčních textů vycházejí z aktuálních apps.json a license-report.json; všech 390 aplikací zůstává REVIEW.
- Komunitní audit: načtení .gitsubtree dokládá deklarovaný původ, nikoli přesný commit ani shodu obsahu. Názvové shody nejsou důkaz duplicit.

Vstupy nejsou připravené k bezpečnému sloučení do normalizovaného katalogu: každý zdrojový audit má neúplné důkazy a odlišnou datovou strukturu. Normalizátor ani testy nebyly spuštěny. Bez buildů, Actions a merge.


### xMasterX – čtvrtá dávka

Na větvi work/deep-audit-xmasterx byla doplněna čtvrtá dávka deseti aplikací: Allstar Firefly, AmiTool, BadUSB MSC, Ballu, BarCode ScannerE, Better Mouse, Bounce, CAN Commander, Carrier a CFS Tag Writer+. U všech deseti byly načteny manifest, app-root LICENSE a jeden hlavní zdrojový soubor. Licence: 5× GPL-3.0 a 5× MIT. Zaznamenány byly deklarované závislosti a čtyři přímé GitHub URL z manifestů. Ballu a Carrier sdílejí stejný blob MIT licence, který zároveň uvádí třetí licence LGPL-2.1 a ESPHome MIT/GPLv3; jejich skutečné pokrytí zdrojů zůstává otevřené.

Aktuální počty po dávce: 170/390 manifestů, 90/390 app-root licencí, 26 hlavních zdrojových souborů, 171 záznamů závislostí (včetně vnořeného pluginu pocsag_pager_send). Detailní dependency review 0/390, uzavřená práva k assetům 0/390, překlad ALLOWED 0, redistribuce ALLOWED 0.


### xMasterX – pátá dávka

Deset dalších manifestů: Battery Reader, BT Remote for Kodi, Calendar, CAN Tools, Chess, Chess Clock, Chief Cooker, City Bloxx, Agentic Remote a Coffee EEPROM. U tří byly načteny app-root MIT licence; sedm přesných root cest LICENSE nebylo nalezeno. U všech deseti byl následně načten hlavní zdrojový soubor; u prvních osmi řádků byla provedena pouze kontrola licenční/copyright hlavičky. Aktuální stav: 180/390 manifestů, 93/390 app-root licencí, 36 hlavních zdrojových souborů, 181 dependency záznamů. Detailní dependency review 0/390, asset rights uzavřeny 0/390, překlad a redistribuce ALLOWED 0.
