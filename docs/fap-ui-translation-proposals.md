# První návrhy českých UI textů

První návrhy jsou připravené pro dvě aplikace, jejichž zdrojové soubory a licenční signály byly dohledány na přesných revizích.

- `translations/review/fap-ui-proposals.json` obsahuje původní text, návrh češtiny, zdrojový soubor, řádek a revizi.
- Návrhy jsou ASCII bez diakritiky, jak vyžaduje displej DONNY BOY CZ.
- Všechny položky mají `approved: false`. Zatím se nesmí automaticky aplikovat.
- Šířka textu v pixelech nebyla změřena. Počet znaků není náhradou za měření fontu.
- Seznam není důkazem úplné extrakce všech UI textů; zejména dynamické řetězce, texty ikon a další UI API vyžadují další analýzu.

## Flashlight

Navrženy čtyři texty: název, instrukce k zapnutí, stav svícení a instrukce k vypnutí. Zdroj má MIT licenci přímo ve složce aplikace. Před distribucí zbývá kontrola závislostí, assetů a zachování notice.

## Anki Remote

Navrženo patnáct textů menu a ovládání. Zdroj má GPL-3.0 LICENSE. Před aplikací překladu je nutná kontrola závislostí, assetů, úplnosti UI extrakce a pixelových limitů.

## Zásada

Tento soubor je návrhový podklad. Neobsahuje upravené upstream zdrojové soubory ani schválení redistribuce FAP.
