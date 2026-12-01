"""Local inference only; no external AI API or credentials."""
import json
import re
import urllib.request
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r'%(?:%|(?:\d+\$)?[-+#0 ]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(?:hh|ll|[hljztL])?[diuoxXfFeEgGaAcspn])|\\(?:[nrt\\"]|x[0-9a-fA-F]+|[0-7]{1,3})|\{[^{}]*\}')

def translate(source: str, context: str = "", max_chars: int | None = None) -> str:
    glossary = json.loads((ROOT / "dictionary/cs.json").read_text())
    words = set(re.findall(r"[a-z]+", source.lower()))
    glossary = {k:v for k,v in glossary.items() if words.intersection(re.findall(r"[a-z]+",k.lower()))}
    payload = {"model": "donny-cz", "stream": False, "format": "json",
               "prompt": "Translate the English UI text to Czech ASCII. Return JSON with translation. Example: Value: %d -> Hodnota: %d. Do not copy English text. Input data: " + json.dumps({"source": source, "context": context,
                                     "glossary": glossary, "max_chars": max_chars}, ensure_ascii=False),
               "options": {"temperature": 0, "num_predict": 512}}
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as response:
        result = json.loads(json.load(response)["response"])["translation"]
    if not isinstance(result, str):
        raise ValueError("Invalid model response")
    result = "".join(c for c in unicodedata.normalize("NFKD", result) if not unicodedata.combining(c))
    if not result.strip() or not result.isascii() or any(ord(c) < 32 and c not in "\n\r\t" for c in result):
        raise ValueError("Invalid display text")
    if TOKEN.findall(source) != TOKEN.findall(result):
        raise ValueError("Changed placeholders or escapes")
    if max_chars is not None and len(result) > max_chars:
        raise ValueError("Text exceeds character limit")
    if result.strip().casefold() == source.strip().casefold() and re.search(r"[A-Za-z]{2,}", TOKEN.sub("",source)):
        raise ValueError("Unchanged text requires explicit glossary review")
    return result

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--context", default="")
    parser.add_argument("--max-chars", type=int)
    args = parser.parse_args()
    print(translate(args.text, args.context, args.max_chars))
