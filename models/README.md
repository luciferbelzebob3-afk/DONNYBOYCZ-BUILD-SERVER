# DONNY BOY CZ — lokální AI

Základ: Qwen2.5 3B přes Ollama, bez placeného API. Jde o konfiguraci existujícího modelu, nikoli nově trénované váhy. Model běží na CPU a přijímá celé věty s kontextem a slovníkem. Váhy se stáhnou při instalaci; nejsou součástí Git repozitáře. Před distribucí vah ověř licenci konkrétní verze modelu (3B má vlastní licenci Qwen).

Po instalaci Ollama spusť `ollama serve` a v druhém terminálu `bash models/setup.sh`. Poté `python3 translator/model.py "Unable to open file" --context "Error dialog"`.

Výstup se kontroluje na ASCII, základní formátovací tokeny a volitelný počet znaků. To není kontrola šířky v pixelech ani úplnosti UI. Model nebyl spuštěn ani změřen. Napojení extraktoru, nezávislé revize, izolované kompilace a GitHub Actions je samostatný krok. Automatické publikování zůstává blokované.
