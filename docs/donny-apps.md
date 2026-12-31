# Katalog aplikací DONNY BOY

Android aplikace DonnyBoy čte `distribution/donny-apps.json`:

```
https://raw.githubusercontent.com/luciferbelzebob3-afk/DONNYBOYCZ-BUILD-SERVER/main/distribution/donny-apps.json
```

Workflow `.github/workflows/donny-apps.yml` (denně, po změně inventáře zdrojů a ručně) ho vytváří ve třech krocích skriptu `scripts/donny_apps.py`:

1. **plan** – vezme poslední stabilní vydání DONNY BOY CZ, stáhne jeho SDK, ověří ho proti `SHA256SUMS.txt` a z `api_symbols.csv` přečte verzi API. Z inventáře `distribution/source-catalog.json` a z vlastních aplikací v `config/own-apps.json` vybere jednu položku na `appid` (pořadí zdrojů: vlastní aplikace, oficiální katalog Flipperu, flipperzero-good-faps, all-the-plugins, Momentum, RogueMaster). U každého repozitáře zjistí licenci přes GitHub API; projde jen licence z `config/license-policy.json`. Aplikace, které se od minulého běhu nezměnily a SDK je stejné, se znovu nestaví.
2. **build** – ve více paralelních úlohách stáhne jen potřebné adresáře zdrojů a každou aplikaci zkompiluje přes uFBT proti SDK DONNY BOY. Co se nesestaví, je pro DONNY BOY nekompatibilní a do katalogu nejde.
3. **publish** – nahraje FAP do vydání `apps-<verze>-<n>` tohoto repozitáře (nejvýš 900 souborů na vydání) a zapíše `distribution/donny-apps.json` s SHA-256, velikostí, licencí, zdrojem a revizí každé aplikace. `distribution/donny-apps-report.json` vypisuje, co selhalo a co nemělo povolenou licenci.

## Vlastní aplikace

Novou verzi vlastní aplikace zveřejní změna `revision` v `config/own-apps.json` na commit v DONNYBOYCZ. `"language": "cs"` patří aplikaci, která je česky už ve zdroji.

## Překlady

`translations/<appid>.json` se spáruje s aplikací podle `appid` (i když se zdroj přesune do jiného repozitáře, jde o týž kód) a použije se, až když v něm je `"reviewed": true` (po zkoušce na zařízení). Přeložená položka má `language: "cs"` a `source_bundle_url` s upraveným zdrojem a licencí. V jiné revizi, než pro kterou překlad vznikl, se použije jen tehdy, když jsou v ní všechny překládané texty a pořád jde o texty displeje. Bez pole `files` se překládají soubory `*.c`; `files` vyjmenuje konkrétní soubory, i C++ a hlavičky. Když překlad nejde použít nebo s ním sestavení selže, sestaví se originál.

Na pull requestu workflow sestaví čtyři aplikace včetně vlastních a k nim všechny aplikace s novým nebo změněným překladem. Nic nezveřejní.

Android aplikace katalog spojí s oficiálním katalogem Flipperu a s all-the-plugins, zobrazí ho jen pro firmware se stejnou hlavní verzí API a stejnou nebo novější vedlejší, a před nahráním do Flipperu ověří SHA-256.
