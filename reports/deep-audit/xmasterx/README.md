# Individuální licenční audit katalogu xMasterX — evidence register

- Zdroj: https://github.com/xMasterX/all-the-plugins
- Auditovaný commit: `c6bb57f874a2f871209beea0382b765702f44ffe`
- Úplný inventář: **390 aplikací** (oprava chyby README: 389 → 390)
- Původní inventura zůstává beze změny; tento report je samostatný navazující výstup.

## Stav skutečného obsahového ověření

Bylo načteno **20 manifestů `application.fam`** a metadata jejich autorů, URL a deklarovaných závislostí. Z toho 18 URL míří na konkrétní projektové repozitáře; jedna je pouze profil autora (calculator) a jedna odkazuje zpět na samotný katalog (eth_troubleshooter). Hlavní zdrojový soubor byl samostatně načten u prvních 8 aplikací; u dalších 12 zatím proběhla kontrola manifestů a dostupných licenčních souborů. Z těchto dalších 12 bylo obsahově přečteno 5 licencí. Bylo načteno **10 app-root licenčních textů**:

| Aplikace | Licence | Důkaz |
|---|---|---|
| airmon | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| bpmtapper | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| caesarcipher | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| color_guess | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| dice | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| esubghz_chat | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| flipper-asteroids | BSD-3-Clause | `2d8a8a74db77adf5d01608ca41b0783a0c954ac5` |
| flipper-dcf77 | GPL-3.0 | `f288702d2fa16d3cdf0035b15a9fcbc552cd88e7` |
| flipper-flashlight | MIT | `28d693a7cc55601c8bc0ec89dd47c464dac5a533` |
| flipper-xbox-controller | MIT | `eac2ddb0c1ed7ca4a249140c7ec9d3d6edce6ef8` |

Tyto licence dovolují změny/redistribuci pouze za svých podmínek; samotný text souboru ještě nedokazuje, že pokrývá všechny přibalené soubory a assety. Všechny aplikace proto zůstávají REVIEW.

## Upstream a vendored závislosti

U airmon a bpmtapper byl navíc načten GPL-3.0 LICENSE také z upstream repozitáře. U 4inrow_game a Snake_2 nebyla nalezena přesná root cesta `LICENSE`; u bluetooth-trigger zůstává načtení upstream licence nevyřešené. Uvedení URL v manifestu není potvrzením původu commitu ani autorských práv.

**eth_troubleshooter** obsahuje vendored `ioLibrary_Driver` (81 inventarizovaných zdrojových souborů). Hlavičky reprezentativních souborů uvádějí WIZnet BSD-style podmínky, zatímco `MQTTClient.c` samostatně odkazuje na Eclipse Public License 1.0 a Eclipse Distribution License 1.0. V kontrolovaných kořenových cestách vendored knihovny nebyl nalezen `LICENSE`, `LICENSE.txt` ani `COPYING`. Jde o smíšené licenční režimy; celá závislost zůstává REVIEW_REQUIRED.

## Souhrn

**390/390 aplikací je zachováno v registru. 20/390 má načtený obsah manifestu, 10/390 má načtený app-root licenční text; 0/390 je povoleno k překladu a 0/390 k redistribuci.** Zbývajících 370 aplikací nemá v tomto běhu obsahově prověřený manifest. Původní inventura uvádí 260 aplikací s přímým licenčním souborem a 130 bez něj; samotná přítomnost souboru není schválením.

- **Překlad:** žádná aplikace zatím nemá doložené kompletní oprávnění pro změnu všech relevantních zdrojů a assetů.
- **Redistribuce:** žádná aplikace zatím nemá doložený úplný řetězec práv včetně závislostí a assetů.
- **Assety:** 3 125 souborů; práva a původ nejsou individuálně doloženy.
- **Závislosti:** 20 manifestů má zaznamenané deklarované závislosti; detailní zdrojový dependency review zůstává otevřen pro všech 390 aplikací.
- **Překladové řetězce:** systematické extrahování UI textů zatím nebylo dokončeno pro žádnou aplikaci.
- Root GPL-3.0 není automaticky přenesena na jednotlivé aplikace.

## Výstupy

- `apps.json` — všech 390 aplikací, zachované cesty, metadata a individuální stav důkazů.
- `license-report.json` — licence, obsahové kontroly, upstream licence a oddělené stavy překladu/redistribuce.
- `dependencies.json` — šest ověřených submodulů, 20 deklarací z manifestů a vendored dependency evidence.
- `asset-audit.json` — inventář assetů a otevřená práva.
- `translation-candidates.json` — žádné automatické ALLOWED; překlad i redistribuce odděleně.

## Omezení a další práce

Nejde o kompletní individuální audit 390 aplikací. Nevyřešené upstreamy, licence, vendored knihovny, assety a UI texty zůstávají REVIEW. Nebyly spuštěny buildy, testy ani GitHub Actions. Nebyl změněn centrální validátor, normalizátor ani původní inventura. Žádné PR nebylo mergnuto.
