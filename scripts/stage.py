"""Fail closed until each real pipeline stage is implemented."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = {
    "catalog": "Chybi adapter oficialniho katalogu a evidence verzi.",
    "translate": "Chybi extraktor, lokalni model a aplikace prekladu.",
    "validate": "Chybi kontrola pokryti UI a validace prekladu.",
    "build": "Chybi pripnuty SDK a izolovane sestaveni FAP.",
    "publish": "Chybi overeny artefakt, licence a publikacni adapter.",
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=STAGES)
    args = parser.parse_args()
    config = json.loads((ROOT / "config/translation.json").read_text())
    if not config.get("full_rescan_on_update") or not config.get("block_unreviewed"):
        raise SystemExit("Neplatna bezpecnostni konfigurace.")
    raise SystemExit(f"{args.stage}: {STAGES[args.stage]}")

if __name__ == "__main__":
    main()
