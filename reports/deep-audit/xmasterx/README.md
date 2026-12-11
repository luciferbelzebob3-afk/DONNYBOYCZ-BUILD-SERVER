# Individuální licenční audit katalogu xMasterX — evidence register

- Zdroj: https://github.com/xMasterX/all-the-plugins
- Auditovaný commit: `c6bb57f874a2f871209beea0382b765702f44ffe`
- Úplný inventář: **390 aplikací** (oprava chyby README: 389 → 390)
- Původní inventura zůstává beze změny; tento report je samostatný navazující výstup.

## Stav skutečného obsahového ověření

Tento běh dokončil pouze dílčí obsahové ověření. Bylo načteno 5 souborů `application.fam` a 2 texty app-root LICENSE (airmon a bpmtapper); oba texty jsou GNU GPL-3.0. Jejich pokrytí všech zdrojových souborů, upstreamových změn a assetů však nebylo právně doloženo, proto zůstávají REVIEW.

**390/390 aplikací je zachováno v registru. 5/390 má ověřený manifest; 2/390 mají načtený text licence; 0/390 je povoleno k překladu a 0/390 k redistribuci.** Zbývajících 385 upstreamů není individuálně ověřeno. Původní inventura uvádí 260 aplikací s přímým licenčním souborem a 130 bez něj; samotná přítomnost souboru není schválením.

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
- **Závislosti:** 390 aplikačních dependency review zůstává otevřeno; šest submodulů má ověřený text licence.
- Root GPL-3.0 není automaticky přenesena na jednotlivé aplikace.

## Výstupy

- `apps.json` — všech 390 aplikací, zachované cesty a individuální stav důkazů.
- `license-report.json` — licence, obsahové kontroly a oddělené stavy překladu/redistribuce.
- `dependencies.json` — šest ověřených submodulů a otevřené kontroly závislostí.
- `asset-audit.json` — inventář assetů a otevřená práva.
- `translation-candidates.json` — žádné automatické ALLOWED; překlad i redistribuce odděleně.

## Omezení a další práce

Nejde o kompletní individuální audit 390 aplikací. Nevyřešené upstreamy, licence, vendored knihovny a assety zůstávají REVIEW. Nebyly spuštěny buildy, testy ani GitHub Actions. Nebyl změněn centrální validátor, normalizátor ani původní inventura. Žádné PR nebylo mergnuto.
