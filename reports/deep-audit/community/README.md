# Deep audit – community FAPs and upstreams

Datum: 2026-12-11  
Větev: `work/deep-audit-community`  
Základ: `work/audit-community-firmware-apps`  
Navazující inventura: PR #6

## Rozsah a ověřené skutečnosti

Původní inventura obsahuje 1 249 aplikací: RogueMaster 991, Momentum-Apps 243 a Official Good FAPs 15. Z ní vychází 1 011 položek bez identifikovaného upstreamu a 238 Momentum položek s deklarovaným .gitsubtree. Licenční soubor je evidován u 845 aplikací; 404 jej nemá. Obsah žádné z 1 249 licencí nebyl v tomto průchodu individuálně ověřen.

Momentum-Apps README na commitu 55a446b1b01bf2a2f98161d704e62cc47075ad30 potvrzuje, že repozitář obsahuje vlastní změny i git subtree importy z původních repozitářů. Firmware commit a submodule commit jsou oddělené: Momentum Firmware d3f89dfe2ef6b01839201598e9be1590cba80322 odkazuje v applications/external na Momentum-Apps 55a446b1b01bf2a2f98161d704e62cc47075ad30.

Byl přečten příklad `2048/.gitsubtree`: upstream URL eugene-kirzhanov/flipper-zero-2048-game, ref main, subdirectory /. Toto dokládá deklaraci zdroje, nikoli přesný upstream commit ani jeho vztah k aktuálnímu obsahu. Proto je stále veden jako nevyřešený.

## Stav tohoto předání

Toto předání je částečný, konzervativní auditní balík – nikoli dokončené prověření všech 1 249 aplikací. V navazujícím průchodu bylo načteno všech 238 kořenových souborů `.gitsubtree` na připnutém commitu Momentum-Apps. Jejich cesty a blob SHA jsou evidovány v `manifest-scan-index.json`. Ve stromu bylo navíc nalezeno 16 vnořených `.gitsubtree` manifestů v knihovnách/závislostech; obsah všech 16 manifestů byl následně načten a evidován. Podrobný rozpis deklarací v `upstream-resolution.json` zatím obsahuje původní vzorek 40 manifestů, nikoli všech 238. V pokračovacím vzorku bylo samostatně prověřeno 10 deklarovaných commit SHA: 9 commit objektů šlo načíst, 1 SHA nebylo v deklarovaném repozitáři nalezeno (`ginkage/FlippAirMouse`, `628593fa346f63f561a23c9c5cf1259ad08b7a46`). Existující commit objekt ale nepotvrzuje shodu celého obsahu aplikace ani správnou ancestry. Nejsou tvrzeny žádné individuálně schválené licence, překlady, redistribuce ani přesné duplicity. Všechna oprávnění zůstávají REVIEW_REQUIRED.

- Upstreamy vyřešené přes přesnou historii/commit: 0.
- Deklarované subtree položky: 238; přímo přečteno 40 manifestů, 198 zbývá.
- Ve 40 přečtených manifestech: 41 URL, 13 explicitních commit tokenů; 4 commit objekty ověřeny, 9 tokenů čeká na ověření.
- Bez identifikovaného upstreamu: 1 011.
- Individuálně přečtené a ověřené licence aplikací: 0.
- Překlad povolen: 0.
- Redistribuce povolena: 0.
- Přesné duplicity prokázané podle source_repository + source_commit + app_path: 0.
- Shodné názvy: 205 skupin; nejde o důkaz duplicitního kódu.

## Soubory

- apps.json – per-app deep-audit index, zachovává identifikátory a pinned inventory metadata.
- license-report.json – samostatný stav překladu a redistribuce pro každou aplikaci.
- dependencies.json – doložené repository-level submodules a nevyřešené app-level dependencies.
- asset-audit.json – inventář assetů a konzervativní stav práv.
- upstream-resolution.json – rozlišení neidentifikovaných a deklarovaných upstreamů.
- duplicate-analysis.json – 205 name-match skupin bez automatické deduplikace.
- translation-candidates.json – kandidáti, všichni s blokátory.

## Pravidla

Kořenová licence firmware se nepřenáší na submoduly, aplikace, vendored knihovny ani assety. Překlad a redistribuce jsou oddělené. Názvová shoda není shoda zdrojového kódu. Neznámé údaje nejsou domýšlené.

## Omezení

Nebyl spuštěn build, test ani GitHub Actions. Původní inventura, centrální validátor ani normalizátor nebyly změněny. PR #6 nebyl upraven ani mergován.
