# Registr zdrojů a licencí DONNY BOY CZ

Tento registr eviduje zdrojové repozitáře používané pro vyhledávání a získávání FAP aplikací. Nejde o plošné právní povolení k překladu ani distribuci.

## Základní pravidla

- Licence repozitáře je pouze první údaj. Rozhodující je licence konkrétní aplikace a její přesné revize.
- U každé aplikace se kontrolují také závislosti, submoduly, fonty, obrázky, binární prostředky a generované soubory.
- Překlad zdrojového kódu a distribuce přeloženého FAP jsou dvě samostatná rozhodnutí.
- Neznámá nebo nedoložená licence znamená blokaci distribuce.
- Katalogové a „awesome“ repozitáře slouží primárně k objevování zdrojů. Licence katalogu se nepřenáší na projekty, na které odkazuje.
- Registr se musí aktualizovat při změně zdroje, větve nebo revize. Před publikací se vždy provede kontrola přesné připnuté revize.

## Aktuální evidence

Strojově čitelný stav je v `config/source-license-registry.json`.

| Zdroj | Licence repozitáře | Použití |
|---|---|---|
| flipperdevices/flipper-application-catalog | Neověřena | Manifesty a odkazy; licence aplikace zvlášť |
| xMasterX/all-the-plugins | GPL-3.0 | Kandidáti aplikací; kontrola každé aplikace |
| RogueMaster/flipperzero-firmware-wPlugins | GPL-3.0 | Kandidáti aplikací; kontrola každé aplikace |
| Next-Flip/Momentum-Firmware | GPL-3.0 | Kandidáti aplikací; kontrola každé aplikace |
| flipperdevices/flipperzero-good-faps | GPL-3.0 | Kandidáti aplikací; kontrola každé aplikace |
| djsime1/awesome-flipperzero | CC0-1.0 | Pouze objevování odkazovaných projektů |
| 123fzero/flipper-zero-awesome | Neověřena | Pouze objevování; nepřebírat obsah |
| RogueMaster/awesome-flipperzero-withModules | CC0-1.0 | Pouze objevování odkazovaných projektů |

## Význam stavů

- **confirmed_repository_level** – GitHub API uvádí SPDX licenci repozitáře; nejde o schválení každé aplikace.
- **unverified** – licence repozitáře nebyla potvrzena; nepředpokládat oprávnění.
- **conditional_per_app_review** – lze pokračovat v technické analýze, ale před překladem/distribucí je nutné potvrdit licenci konkrétní aplikace a rozsah.
- **discovery_only** – zdroj slouží k nalezení projektů; obsah odkazovaných projektů se posuzuje podle jejich vlastních licencí.
- **blocked_pending_revision_review** – distribuce je blokovaná do dokončení auditu konkrétní revize.

## Napojení na licenční bránu

Tento registr je orientační index zdrojů. Konečné rozhodnutí provádí per-app audit popsaný v [license-review.md](license-review.md), který je svázaný s přesnou revizí, podadresářem aplikace a hashi licenční i dependency evidence. Ruční schválení se nikdy nepřenáší na novou revizi.

## Poznámka k oficiálnímu katalogu

Příspěvková pravidla oficiálního katalogu požadují, aby aplikace odesílané do katalogu měly open-source licenci dovolující katalogu sestavení a distribuci binární podoby. To samo o sobě neuděluje stejnou licenci katalogovému repozitáři ani aplikacím, které jsou v něm pouze uvedené.

Zdroj: https://github.com/flipperdevices/flipper-application-catalog/blob/main/documentation/Contributing.md
