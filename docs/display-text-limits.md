# Kolik textu se vejde na displej

Displej má 128 x 64 px. Písma nejsou stejně široká (kromě Keyboard a číslic), proto rozhoduje šířka v pixelech, ne počet znaků.
Změřeno `translator/font_metrics.py` z firmwaru DONNY BOY (revize 8419d4a, shodné výsledky pro 9f4202e).

| Písmo | Použití | Znaků na celý řádek (běžný český text) | Nejméně (nejširší znaky) |
|---|---|---|---|
| FontPrimary | nadpisy | asi 25 | 11 |
| FontSecondary | běžný text | asi 30 | 14 |
| FontKeyboard | klávesnice, výpisy | 21 | 21 |
| FontBigNumbers | velké číslice | 10 | 10 |

Skutečné místo na řádku je `128 - x` (počátek textu) minus šířka obrázku nebo animace a posuvníku vedle textu.
Text zarovnaný na střed nebo doprava se počítá podle kotvy. Řádků se pod sebe vejde zhruba 5 až 6, s nadpisem a tlačítky méně.
Obrázek je nutné zjistit z kódu každé obrazovky (`canvas_draw_icon`, `widget_add_icon_element`, `popup_set_icon`); tabulka ho nezná.
Rozhodující zkouška je zobrazení na zařízení.
