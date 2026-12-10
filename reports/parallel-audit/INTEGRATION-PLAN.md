# Integrační plán paralelních licenčních auditů

**Stav:** pracovní integrační specifikace  
**Základ:** `work/license-audit-hardening`  
**Účel:** připravit bezpečné sloučení výstupů Session 1–4. Tento dokument sám o sobě žádnou aplikaci neschvaluje.

## 1. Vstupy

| Session | Zdroj | Očekávaný adresář |
|---|---|---|
| 1 | Oficiální Flipper Application Catalog | `reports/parallel-audit/official-catalog/` |
| 2 | xMasterX All The Plugins | `reports/parallel-audit/xmasterx/` |
| 3 | RogueMaster, Momentum, Good FAPs | `reports/parallel-audit/community/` |
| 4 | Schéma a validátor | `schemas/parallel-audit.schema.json`, `scripts/parallel_audit_validator.py` |

Při převzetí každého vstupu zaznamenat PR URL, head branch, head SHA, base SHA, čas kontroly a seznam skutečně přítomných souborů. Samotná existence větve nebo PR není důkazem dokončení auditu.

## 2. Identita aplikace a deduplikace

Primární identita záznamu je kombinace:

`source_repository + source_commit + app_path`

Pokud audit doloží původní upstream aplikace, evidovat navíc její kanonickou identitu:

`upstream_repository + upstream_commit + upstream_path`

Pravidla:

- Stejný název nikdy nestačí k deduplikaci.
- Stejný upstream, ale odlišný commit nebo cesta, jsou samostatné revize a musí zůstat dohledatelné.
- Forky stejné aplikace se propojí jako varianty jedné upstream rodiny; nesmažou se jejich samostatné licenční důkazy.
- Neznámý upstream se nesmí odhadnout podle názvu, autora ani podobnosti souborů.
- Při konfliktu metadat zachovat všechny zdrojové záznamy a označit konflikt k ručnímu posouzení.

## 3. Evidence a důvěryhodnost licence

Každé licenční tvrzení musí být svázáno s přesnou revizí a rozsahem, pro který platí:

- zdrojový repozitář a commit SHA,
- cesta k souboru LICENSE/COPYING/NOTICE nebo k licenční hlavičce,
- SPDX identifikátor pouze tehdy, když jej důkaz skutečně podporuje,
- hash důkazního souboru, pokud jej audit poskytl,
- rozsah licence: aplikace, konkrétní soubor, knihovna, font, obrázek, zvuk nebo jiný asset,
- nevyřešené rozpory a chybějící důkazy.

Licence nadřazeného firmware či katalogu se nesmí automaticky přenést na aplikace, submoduly, závislosti ani assety.

## 4. Dvě nezávislé rozhodovací osy

Překlad a redistribuce se vyhodnocují odděleně.

### Překlad

- `TRANSLATION_ALLOWED` pouze při doloženém oprávnění upravovat relevantní součásti.
- `TRANSLATION_REVIEW_REQUIRED` při neúplných, rozporných nebo nejednoznačných důkazech.
- `TRANSLATION_BLOCKED` při doloženém zákazu nebo nesplnitelné podmínce úprav.

### Redistribuce

- `REDISTRIBUTION_ALLOWED` pouze při doloženém oprávnění distribuovat konkrétní upravený výstup a splnění všech povinností.
- `REDISTRIBUTION_REVIEW_REQUIRED` při chybějící evidenci, nejasných závislostech, assetech či povinnostech.
- `REDISTRIBUTION_BLOCKED` při doloženém zákazu nebo neslučitelných podmínkách.

Povolený překlad neznamená povolenou redistribuci. Povolená redistribuce původní aplikace automaticky neznamená povolení redistribuce upravené verze.

## 5. Konzervativní integrační pravidla

Při slučování:

1. Zachovat původní raw auditní soubory beze změny.
2. Normalizovat pouze názvy polí a formát hodnot podle schváleného JSON Schema.
3. Neodstraňovat duplicitní záznamy; vytvořit vazby mezi duplicitami a vybrat kanonický záznam až po kontrole původu.
4. Chybějící nebo neověřenou licenci převést nejvýše na `TRANSLATION_REVIEW_REQUIRED` a `REDISTRIBUTION_REVIEW_REQUIRED`, nikdy na ALLOWED.
5. Konfliktní důkazy neslučovat do jediného tvrzení; zachovat každý důkaz i jeho původ.
6. Záznam s chybějícím source commit, cestou nebo důkazem licence nesmí projít jako schválený.
7. Validátor nesmí automaticky udělovat právní clearance; pouze kontroluje úplnost, konzistenci a formální pravidla.

## 6. Kontrola před vytvořením sjednoceného katalogu

- [ ] Všechny čtyři PR jsou otevřené a jejich head SHA byly načteny.
- [ ] Každý auditní JSON odpovídá finálnímu schématu Session 4.
- [ ] Počty záznamů odpovídají souhrnným reportům jednotlivých sessions.
- [ ] Každý záznam obsahuje přesnou zdrojovou revizi a cestu.
- [ ] Duplicity jsou propojené, nikoli bez evidence smazané.
- [ ] Licence a důkazy jsou kontrolované v rozsahu aplikace i jejích závislostí a assetů.
- [ ] Překladové a distribuční stavy jsou validované nezávisle.
- [ ] Nevyřešené případy zůstávají ve stavu REVIEW_REQUIRED nebo BLOCKED.
- [ ] Výstupní report obsahuje počty podle zdroje, licenčního stavu a obou rozhodovacích os.
- [ ] Neproběhlo žádné sloučení PR ani vydání bez samostatného svolení.

## 7. Výstupní struktura po integraci

Doporučená cílová struktura (finální názvy přizpůsobit schématu Session 4):

- `reports/parallel-audit/raw/` – neměnné kopie vstupních auditů s metadaty původu.
- `reports/parallel-audit/normalized/` – normalizované záznamy jednotlivých zdrojů.
- `reports/parallel-audit/duplicates.json` – propojené duplicity a varianty.
- `reports/parallel-audit/conflicts.json` – rozpory čekající na ruční kontrolu.
- `config/application-license-catalog.json` – sjednocený katalog až po úspěšné validaci.
- `reports/parallel-audit/FINAL-REPORT.md` – souhrn, omezení a neuzavřené případy.

Tato struktura je návrh. Před zavedením se musí porovnat s existující architekturou a výstupy Session 4, aby nevznikly duplicitní zdroje pravdy.
