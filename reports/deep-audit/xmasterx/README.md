# Individuální licenční audit katalogu xMasterX — evidence register

- Zdroj: https://github.com/xMasterX/all-the-plugins
- Auditovaný commit: `c6bb57f874a2f871209beea0382b765702f44ffe`
- Úplný inventář: **390 aplikací** (oprava chyby README: 389 → 390)
- Původní inventura zůstává beze změny; tento report je samostatný navazující výstup.

## Stav skutečného obsahového ověření

Bylo načteno **8 manifestů `application.fam`** a hlavní zdrojový soubor každé z těchto aplikací. Bylo načteno **5 app-root licenčních textů**: airmon, bpmtapper, caesarcipher, color_guess a dice. Všech pět obsahuje GNU GPL v3. U airmon a bpmtapper byl navíc načten GPL-3.0 LICENSE také z upstream repozitáře.

U 4inrow_game a Snake_2 nebyl nalezen přesný root soubor `LICENSE` v upstream repozitáři; kontrola se týkala pouze této konkrétní cesty. U bluetooth-trigger zůstává načtení upstream licence nevyřešené. Samotné vyčtení upstream URL z manifestu není ověřením původu commitu ani autorských práv.

**390/390 aplikací je zachováno v registru. 8/390 má ověřený obsah manifestu a metadata, 5/390 má načtený text app-root licence; 0/390 je povoleno k překladu a 0/390 k redistribuci.** Zbývajících 382 aplikací nemá v tomto běhu obsahově prověřený manifest. Původní inventura uvádí 260 aplikací s přímým licenčním souborem a 130 bez něj; samotná přítomnost souboru není schválením.

## Dílčí upstream kontrola

| Aplikace | Upstream licence | Výsledek |
|---|---|---|
| airmon | GPL-3.0 | LICENSE text načten, blob `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| bpmtapper | GPL-3.0 | LICENSE text načten, blob `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| 4inrow_game | root LICENSE nenalezen | kontrolována pouze přesná root cesta |
| Snake_2 | root LICENSE nenalezen | kontrolována pouze přesná root cesta |
| bluetooth-trigger | nevyřešeno | načtení skončilo chybou |

## Submoduly — samostatná licence

Všech šest submodulů bylo ověřeno na připnutých commitech. Čtyři mají text GPL-3.0 a dva MIT:

| Submodul | Commit | Licence |
|---|---|---|
| filter-scout | `e536e27449d64dd53018c0ff705cb38a9b83d16f` | GPL-3.0 |
| flipper-dallas-tester | `4e5efb3aba12f2ac499dfb9ad03a4dc6c27e3ec6` | GPL-3.0 |
| multi_fuzzer | `4a91b5be7bf72f52e76404750bb9c992887e1849` | MIT |
| subbrute | `f05b7d0368d34ba2c154a34d930f99345a9c7e18` | MIT |
| super-sniffer-card | `14bb1ca1a99fdbc87b6f4593f738fca530be4ee4` | GPL-3.0 |
| varta | `1c4f32d046a71f2a9b714a3eb8fcffc136faa3c4` | GPL-3.0 |

## Rozhodnutí

- **Překlad:** žádná aplikace zatím nemá doložené kompletní oprávnění pro změnu všech relevantních zdrojů a assetů.
- **Redistribuce:** žádná aplikace zatím nemá doložený úplný řetězec práv včetně závislostí a assetů.
- **Assety:** 3 125 souborů v inventuře; práva a původ nejsou individuálně doloženy.
- **Závislosti:** osm manifestů má zaznamenané deklarované `requires`/`fap_libs`; úplný zdrojový dependency review zůstává otevřen pro všech 390 aplikací.
- Root GPL-3.0 není automaticky přenesena na jednotlivé aplikace.

## Výstupy

- `apps.json` — všech 390 aplikací, zachované cesty, metadata a individuální stav důkazů.
- `license-report.json` — licence, obsahové kontroly, upstream licence a oddělené stavy překladu/redistribuce.
- `dependencies.json` — šest ověřených submodulů, osm deklarací z manifestů a otevřené kontroly závislostí.
- `asset-audit.json` — inventář assetů a otevřená práva.
- `translation-candidates.json` — žádné automatické ALLOWED; překlad i redistribuce odděleně.

## Omezení a další práce

Nejde o kompletní individuální audit 390 aplikací. Nevyřešené upstreamy, licence, vendored knihovny, assety a UI texty zůstávají REVIEW. Nebyly spuštěny buildy, testy ani GitHub Actions. Nebyl změněn centrální validátor, normalizátor ani původní inventura. Žádné PR nebylo mergnuto.
