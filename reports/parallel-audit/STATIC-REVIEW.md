# Statická kontrola integrace paralelních auditů

Kontrola: 2026-12-11
Větev: `work/integration-normalizer`
Rozsah: normalizátor, JSON Schema, centrální validátor, licenční politika a dokumentace.
Metoda: čtení aktuálních souborů přes GitHub; žádný skript, test, build ani GitHub Actions nebyly spuštěny.

## Závažné nálezy

### 1. Překladová brána neověřuje klasifikaci licence podle centrální politiky
Soubor `scripts/parallel_audit_validator.py` vyžaduje pro `TRANSLATION_ALLOWED` hodnotu `modification_permission=true`, ale nevyhodnotí výsledek `license_policy.classify()`. Klasifikace se nyní používá pouze pro konflikt s `REDISTRIBUTION_ALLOWED`. Proto může neznámý nebo nepodporovaný licenční identifikátor projít překladovou branou, pokud je ručně vyplněno oprávnění k úpravám.

**Náprava:** Při `TRANSLATION_ALLOWED` vyžadovat známou licenci přijatou centrální politikou, doložený původ a přesnou revizi; neznámé nebo politikou blokované licence nesmějí projít.

### 2. Neúplný původ je pouze varování i při stavu TRANSLATION_ALLOWED
Validátor vytváří `PROVENANCE_INCOMPLETE` jako varování, ale neblokuje `TRANSLATION_ALLOWED`, pokud chybí přesný commit nebo ověřitelný licenční důkaz.

**Náprava:** Pro stav ALLOWED vyžadovat repository, 40znakový commit, konkrétní app_path a URL nebo hash licenčního důkazu. Placeholder `UPSTREAM_PATH_UNRESOLVED/*` nemůže sloužit jako identita schválené aplikace.

### 3. Výchozí stav distribuce je v pravidlech nejednotný
`VALIDATION-RULES.json` uvádí `REDISTRIBUTION_BLOCKED` jako výchozí stav při neprokázání, zatímco normalizované inventury používají `REDISTRIBUTION_REVIEW_REQUIRED`. Je potřeba sjednotit významy v politice a dokumentaci. Samotná normalizace nesmí převádět REVIEW na ALLOWED ani zamlčet neznámé údaje.

## Další technická rizika

- Normalizátor kontroluje licenční identifikátor jednoduchým regulárním výrazem, nikoli úplným SPDX parserem. Výsledný validátor proto musí být autoritativní a nepodporované hodnoty musí zůstat blokované.
- Normalizátor převádí neznámé závislosti a assety na seznamy bez licenčních údajů. To je konzervativní, ale prázdný seznam nesmí být interpretován jako potvrzení, že aplikace žádné závislosti nebo assety nemá.
- Oficiální katalog má jen neúplný index Code Search; normalizátor správně zachovává katalogový manifest odděleně od neznámé upstream cesty.
- xMasterX README má rozpor 389 vs. 390 záznamů; oprava je přidělena samostatné auditní session.
- Duplicitní identita s neznámým repozitářem/commitem může být v validátoru označena jako duplicita. Takové případy vyžadují zvláštní zacházení jako neúplná identita, ne automatické sloučení.
- `license_policy.py` rozlišuje `notice`, `additional_notice` a `source`; tyto kategorie se nesmějí zaměňovat za obecné právní schválení.

## Bezpečnostní závěr

Žádná aplikace nesmí získat překladové nebo distribuční oprávnění pouze normalizací. Před převodem auditů je nutné zpřísnit překladovou bránu a sjednotit výchozí stavy. Výstupy tří zdrojových auditů zůstávají nezměněné.

## Neprovedené kroky

- Nebyly spuštěny testy ani normalizátor.
- Nebyly spuštěny buildy ani GitHub Actions.
- Nebyl proveden merge.
