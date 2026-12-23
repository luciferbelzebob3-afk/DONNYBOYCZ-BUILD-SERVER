# První kandidáti FAP pro českou lokalizaci

Tento seznam vznikl z pěti skutečně načtených manifestů oficiálního katalogu a ze stromů zdrojových repozitářů na přesných revizích uvedených v manifestech. Není to úplný audit katalogu.

Strojově čitelná evidence: `config/application-license-candidates.json`.

## Výsledek první kontroly

| Aplikace | Zdroj | Zjištěná licence | Stav překladu |
|---|---|---|---|
| Anki Remote | Blue5GD/Anki-Remote | GPL-3.0, LICENSE v kořeni zdroje | Příprava po kontrole závislostí a assetů |
| Flashlight | xMasterX/all-the-plugins | MIT, LICENSE přímo ve složce aplikace | Příprava po kontrole závislostí a assetů |
| FlipWiFi | jblanked/FlipWiFi | V připnutém stromu nebyl nalezen licenční soubor | Blokováno do vyjasnění licence |
| ESP32 WiFi Marauder | 0xchocolate/flipperzero-wifi-marauder | GPL-3.0, LICENSE v kořeni zdroje | Příprava po kontrole rozsahu a bezpečnosti |
| Tetris Game | xMasterX/all-the-plugins | Kořen repozitáře GPL-3.0, ale bez licence v podadresáři aplikace | Čeká na ověření rozsahu licence |

## Důležité poznámky

- Licence byla ověřena na konkrétní revizi zdroje z manifestu, nikoli pouze na aktuální větvi.
- U Flashlight je přímo v adresáři aplikace nalezen MIT soubor; jeho copyright a permission notice musí zůstat zachovány.
- U Anki Remote a ESP32 WiFi Marauder byl nalezen GPL-3.0 soubor v kořeni zdrojového repozitáře. Před distribucí je nutné prověřit závislosti, assety a povinnosti GPL.
- U Tetrisu nestačí automaticky převzít licenci celého repozitáře pro každý podadresář. Je nutné potvrdit původ a pokrytí konkrétní aplikace.
- U FlipWiFi nebyl v připnutém zdrojovém stromu nalezen licenční soubor. Překlad ani distribuce se zatím nepovolují.
- Popis FlipWiFi uvádí deauthentication funkce. Je označen k samostatné bezpečnostní kontrole; tato lokalizační práce nebude rozšiřovat ani vysvětlovat útočné funkce.

## Co ještě není hotové

Zatím nebyla extrahována UI textová vrstva, nebyly vytvořeny české překlady, nebyla kontrolována šířka textů na displeji a nebyly sestaveny FAP soubory. Všech pět aplikací má distribuci blokovanou do uzavření licenčního auditu.
