# Individuální licenční audit katalogu xMasterX — evidence register

- Zdroj: https://github.com/xMasterX/all-the-plugins
- Auditovaný commit: `c6bb57f874a2f871209beea0382b765702f44ffe`
- Úplný inventář: **390 aplikací** (oprava chyby README: 389 → 390)
- Původní inventura zůstává beze změny; tento report je samostatný navazující výstup.

## Stav skutečného obsahového ověření

Bylo načteno **200 manifestů `application.fam`** (součet ověřený podle apps.json po páté dávce). Z nich 97 obsahuje URL metadata; 77 míří na konkrétní projektový repozitář, zbývající URL jsou profil autora, odkaz na kolekci, podcestu nebo projektový web. Hlavní zdrojový soubor byl načten u 46 aplikací; u všech zůstává otevřeno úplné extrahování UI řetězců a kontrola licencí závislostí a assetů.

Bylo načteno **110 app-root licenčních textů** napříč šesti navazujícími dávkami.

| Licence | Počet |
|---|---:|
| GPL-3.0 | 45 |
| MIT | 50 |
| BSD-3-Clause | 3 |
| BSD-2-Clause | 1 |
| CC0-1.0 | 1 |
| Apache-2.0 | 2 |

Tyto licence dovolují změny/redistribuci pouze za svých podmínek; samotný text souboru ještě nedokazuje, že pokrývá všechny přibalené soubory a assety. Všechny aplikace proto zůstávají REVIEW.

## Upstream a vendored závislosti

U airmon a bpmtapper byl navíc načten GPL-3.0 LICENSE také z upstream repozitáře. U 4inrow_game a Snake_2 nebyla nalezena přesná root cesta `LICENSE`; u bluetooth-trigger zůstává načtení upstream licence nevyřešené. Uvedení URL v manifestu není potvrzením původu commitu ani autorských práv.

**eth_troubleshooter** obsahuje vendored `ioLibrary_Driver` (81 inventarizovaných zdrojových souborů). Hlavičky reprezentativních souborů uvádějí WIZnet BSD-style podmínky, zatímco `MQTTClient.c` samostatně odkazuje na Eclipse Public License 1.0 a Eclipse Distribution License 1.0. V kontrolovaných kořenových cestách vendored knihovny nebyl nalezen `LICENSE`, `LICENSE.txt` ani `COPYING`. Jde o smíšené licenční režimy; celá závislost zůstává REVIEW_REQUIRED.

Další otevřené závislosti: `totp` deklaruje wolfssl, base32, polyfills a roll_value; `subghz_wardriving` obsahuje minmea/ubox zdrojové soubory. `gps_nmea_uart` a `nearby_files` také deklarují nebo používají minmea. Jejich licence a původ je nutné kontrolovat odděleně od app-root licence. Manifest POCSAG navíc definuje samostatný plugin `pocsag_pager_send`, který závisí na hlavní aplikaci.

## Souhrn

**390/390 aplikací je zachováno v registru. 200/390 má načtený obsah manifestu, 110/390 má načtený app-root licenční text; 0/390 je povoleno k překladu a 0/390 k redistribuci.** Zbývajících 210 aplikací nemá v tomto běhu obsahově prověřený manifest. Původní inventura uvádí 260 aplikací s přímým licenčním souborem a 130 bez něj; samotná přítomnost souboru není schválením.

- **Překlad:** žádná aplikace zatím nemá doložené kompletní oprávnění pro změnu všech relevantních zdrojů a assetů.
- **Redistribuce:** žádná aplikace zatím nemá doložený úplný řetězec práv včetně závislostí a assetů.
- **Assety:** 3 125 souborů; práva a původ nejsou individuálně doloženy.
- **Závislosti:** 181 záznamů závislostí z manifestů je zaznamenáno; detailní zdrojový dependency review zůstává otevřen pro všech 390 aplikací.
- **Překladové řetězce:** systematické extrahování UI textů zatím nebylo dokončeno pro žádnou aplikaci.
- Root GPL-3.0 není automaticky přenesena na jednotlivé aplikace.

## Výstupy

- `apps.json` — všech 390 aplikací, zachované cesty, metadata a individuální stav důkazů.
- `license-report.json` — licence, obsahové kontroly, upstream licence a oddělené stavy překladu/redistribuce.
- `dependencies.json` — šest ověřených submodulů, 171 záznamů závislostí z manifestů a vendored dependency evidence.
- `asset-audit.json` — inventář assetů a otevřená práva.
- `translation-candidates.json` — žádné automatické ALLOWED; překlad i redistribuce odděleně.

## Omezení a další práce

Nejde o kompletní individuální audit 390 aplikací. Nevyřešené upstreamy, licence, vendored knihovny, assety a UI texty zůstávají REVIEW. Nebyly spuštěny buildy, testy ani GitHub Actions. Nebyl změněn centrální validátor, normalizátor ani původní inventura. Žádné PR nebylo mergnuto.


## Navazující dávka – 10 dalších manifestů

Na pinned collection commitu byly načteny manifesty: `fpz_cntdown_timer-main`, `uni_temp`, `usb_i2s`, `video_game_module_tool`, `wav_player`, `weather_station`, `wifi_marauder_companion`, `wifi_scanner`, `zombiez` a `24cxxprog`. Blob SHA a deklarace `requires` jsou v `manifest-followup-batch.json`. Obsahově byly načteny také dva hlavní zdrojové soubory (`usb_i2s.c`, `i2c_24c02_app.cpp`).

Nově přečtené app-root licence: `usb_i2s` MIT, `wifi_marauder_companion` GPL-3.0 a `24cxxprog` MIT. Všechny tři zůstávají REVIEW: nebyl uzavřen rozsah licence vůči všem souborům, závislostem a assetům. U sedmi uvedených aplikací nebyla na přesné app-root cestě `LICENSE` nalezena; nejde o důkaz, že licence neexistuje jinde nebo v upstreamu.


## Navazující dávka 2 – dalších 10 manifestů

Na pinned collection commitu byly načteny manifesty `DVD-Bounce`, `FlipBIP`, `Flipper-Zero-Space-Impact-II`, `FlipperATM`, `FlipperArduventure`, `FlipperCatacombs`, `FlipperDrivin`, `FlipperGolf`, `FlipperMysticBalloon` a `FlipperPrinceOfArabia`. U šesti aplikací byly přečteny celé app-root MIT texty: FlipBIP, FlipperATM, FlipperArduventure, FlipperCatacombs, FlipperMysticBalloon a FlipperPrinceOfArabia. Hlavní zdrojové soubory byly načteny u všech šesti; blob SHA jsou v `manifest-followup-batch-2.json`.

**Významná výjimka:** licence FlipperArduventure výslovně vylučuje story, postavy, sprity, tiles, design a art z MIT licence. Práva k těmto assetům proto nejsou MIT licencí pokryta a jejich použití je blokované do doložení samostatného svolení. U FlipBIP manifest deklaruje privátní knihovnu `crypto`; rozsáhlý vendored strom vyžaduje samostatný licenční audit jednotlivých komponent. Ani jedna z těchto aplikací není schválena k redistribuci.


## Navazující dávka 3 – dalších 10 manifestů a 10 licencí

Na pinned collection commitu byly načteny manifesty `FlipperWolfenstein`, `LORA_term`, `Matagotchi`, `ServoTesterApp`, `SimonSays`, `TagTinker`, `ac_detector`, `ai_composer`, `air_labyrinth` a `airmouse`. Všech deset odpovídajících app-root licenčních textů bylo načteno celé: 4× GPL-3.0, 5× MIT a 1× Apache-2.0. Přesné cesty a blob SHA jsou v `manifest-followup-batch-3.json`.

U `airmouse` manifest deklaruje tři privátní knihovny senzorových ovladačů (`bmi160-api`, `lsm6ds3tr-api`, `lsm6dso-api`), jejichž původ a licence nebyly samostatně ověřeny. `TagTinker` deklaruje více subsystémových závislostí; jejich zdrojová kontrola zůstává otevřená. Všech deset aplikací zůstává REVIEW.


## Navazující dávka 4 – 10 dalších manifestů, licencí a zdrojových souborů

Na pinned collection commitu byly obsahově načteny manifesty a app-root LICENSE soubory: Allstar Firefly, AmiTool, BadUSB MSC, Ballu, BarCode ScannerE, Better Mouse, Bounce, CAN Commander, Carrier a CFS Tag Writer+. U každé položky byl načten také jeden hlavní zdrojový soubor; cesty a blob SHA jsou v manifest-followup-batch-4.json.

- Licence: 5× GPL-3.0 (AmiTool, BadUSB MSC, BarCode ScannerE, Better Mouse, CAN Commander) a 5× MIT (Allstar Firefly, Ballu, Bounce, Carrier, CFS Tag Writer+).
- Přímé GitHub URL v manifestech: AmiTool, BadUSB MSC, Bounce a CFS Tag Writer+. URL metadata nejsou důkazem přesného upstream commitu ani shody obsahu.
- Deklarované závislosti: mbedtls u AmiTool a CFS Tag Writer+; assets/ble_profile u BadUSB MSC; infrared u Ballu a Carrier; assets u BarCode ScannerE; gui/storage/notification u Bounce; gui u CAN Commander.
- Ballu a Carrier používají stejný blob app-root MIT licence. Text licence zároveň uvádí třetí strany a samostatné licence (mimo jiné LGPL-2.1 a ESPHome MIT/GPLv3); pokrytí konkrétních komponent nebylo ověřeno.
- U CAN Commander manifest uvádí lokální soubory knihovny, jejichž původ a licenční pokrytí zůstává otevřené.

Po dávce 4 je obsah manifestu načten u 170/390 aplikací a app-root licence je obsahově identifikována u 90/390. Bylo načteno 26 hlavních zdrojových souborů. Dependency registr obsahuje 171 záznamů: 170 aplikací a samostatný vnořený plugin pocsag_pager_send. Detailní dependency review je stále 0/390; asset rights jsou uzavřeny u 0/390. Překlad ALLOWED: 0. Redistribuce ALLOWED: 0.


## Navazující dávka 5 – dalších 10 manifestů

Na pinned collection commitu byly načteny manifesty `battery_reader`, `bt_hid_kodi`, `calendar`, `can_tools`, `chess`, `chess_clock`, `chief_cooker`, `citybloxx`, `claude_remote_ble` a `coffee_eeprom`. Obsah tří app-root licencí byl načten celý: Chess, Chief Cooker a City Bloxx (vše MIT). Přesná root cesta `LICENSE` v dalších sedmi aplikacích v tomto commitu vrátila NOT_FOUND; alternativní názvy licenčních souborů a upstream podmínky tím nejsou vyloučeny. Deklarace závislostí a manifest SHA jsou v `manifest-followup-batch-5.json`. Všechny aplikace zůstávají REVIEW.


Dávka 5: navíc bylo načteno deset hlavních zdrojových souborů (`battery_reader`, `bt_hid_kodi`, `calendar`, `can_tools`, `chess`, `chess_clock`, `chief_cooker`, `citybloxx`, `claude_remote_ble`, `coffee_eeprom`). U každého byla zkontrolována první osmice řádků kvůli licenčním/copyright hlavičkám; v tomto prefixu nebyla nalezena explicitní notice. Nejde o kompletní audit hlaviček ani zdrojového obsahu. `chief_cooker.cpp` je pouze krátký generovaný wrapper; vlastní implementace je rozprostřená v dalších souborech.


## Navazující dávka 6 – dalších 10 manifestů, licencí a zdrojů

Na pinned collection commitu byly načteny manifesty `combocracker`, `controller_ducky`, `coolix_ac_remote`, `crane_remote`, `cross_remote`, `crypto_dictionary_book`, `daikin_ac_remote`, `dcf77_clock_spoof`, `delonghi_ac_remote` a `drifter`. Bylo přečteno všech devět dostupných app-root licenčních textů: 3× GPL-3.0, 5× MIT a 1× Apache-2.0; přesná root cesta `LICENSE` u `cross_remote` vrátila NOT_FOUND. Bylo načteno také deset hlavních zdrojových souborů. `drifter.c` obsahuje explicitní GPL-3.0-or-later hlavičku, která souhlasí s root GPL-3.0. U ostatních zdrojů byla kontrolována první osmice řádků; nejde o úplný source audit. Přesné SHA a cesty jsou v `manifest-followup-batch-6.json`.


## Navazující dávka 7 – dalších 10 manifestů, licencí a zdrojů

Byly načteny manifesty `flipcrypt`, `flipjump`, `flipper-fighter-jet`, `flipper-keyller`, `flipper-race-game`, `flipper-rfid-metal-detector`, `flipper-theme-manager`, `flipper-tina`, `flipper_atomicdiceroller` a `flipper_ccid_app`. Osm aplikací má načtený app-root LICENSE (3× GPL-3.0, 5× MIT); u `flipper-fighter-jet` nebyla nalezena přesná root LICENSE, zatímco `flipper_atomicdiceroller` má v hlavním zdroji pouze CC0-1.0 hlavičku, která je evidována jako zdrojový notice, nikoli potvrzení rozsahu licence pro všechny komponenty. Bylo načteno deset reprezentativních zdrojových souborů.

Zvláštní nálezy: `flipcrypt` obsahuje 78 zdrojových souborů a tři Dolphin-themed obrazové assety; `flipper_ccid_app` obsahuje vendored `ccid_protocol.h` s explicitní Apache-2.0 notice uvnitř app-root GPL-3.0 projektu; `flipper-tina` má GPLv3 notice i v `app.c`; `flipper_atomicdiceroller` deklaruje `mbedtls`. Všechny tyto případy vyžadují další kontrolu zdrojů, závislostí a assetů.

Po dávce 7: 200/390 manifestů a 110/390 app-root licenčních textů obsahově načteno; reprezentativní zdrojový soubor načten u 56 aplikací. Překlad ALLOWED: 0. Redistribuce ALLOWED: 0. Detailní dependency review a asset rights zůstávají otevřené.


## Navazující dávka 8 – dalších 10 manifestů, licencí a zdrojů

Byly načteny manifesty `flipper_chronometer`, `flipper_evil_portal`, `flipper_hero`, `flipper_letterbeacon`, `flipper_longwave_clock`, `flipper_plane`, `flipper_radsens`, `flipper_sub_dup`, `flipper_task_tracker` a `flipper_tesla_mod`. Šest aplikací má app-root LICENSE (2× MIT, 3× GPL-3.0 a 1× AGPL-3.0); u čtyř nebyla přesná root LICENSE nalezena. Dva zdrojové soubory obsahují CC0-1.0 notice, evidované pouze jako zdrojová hlavička, nikoli potvrzení rozsahu pro všechny komponenty. Bylo načteno deset reprezentativních zdrojových souborů.

Bezpečnostní výjimky: lokalizace `flipper_evil_portal` je pozastavena kvůli funkci captive-portal, která může usnadňovat získávání přihlašovacích údajů; `flipper_tesla_mod` je pozastaven kvůli popsaným funkcím obcházení omezení FSD a potlačení upozornění řidiče. Nejde o licenční rozhodnutí, ale o samostatnou bezpečnostní bránu.

Další nálezy: `flipper_hero` přebírá zvukový kód Doom a výslovně odkazuje na svolení MMX, které je nutné doložit; `flipper_longwave_clock` používá AGPL-3.0. Po dávce 8: 210/390 manifestů, 116/390 app-root licenčních textů a 66 reprezentativních zdrojových souborů. Překlad ALLOWED: 0. Redistribuce ALLOWED: 0.


## První kompletní UI extrakce – RFID Metal Detector

U `flipper-rfid-metal-detector` byl načten celý jediný aplikační zdrojový soubor (347 řádků) a zkontrolovány všechny jeho UI řetězce. Připraveno 8 českých návrhů a zachovány formátovací specifikátory `%u` a `%s`; navigační nápověda a interní identifikátory zůstávají beze změny. Výsledek je v `ui-extraction-flipper-rfid-metal-detector.json`. Jde o návrh, nikoli schválený překlad: upstream původ není potvrzen, práva k jednomu PNG assetu nejsou ověřena a pixelová šířka nebyla změřena na cílovém fontu. Zdrojový kód nebyl změněn.
