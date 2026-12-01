"""Local inference only; no external AI API or credentials."""
import json
import re
import urllib.request
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r'%(?:%|(?:\d+\$)?[-+#0 ]*(?:\d+|\*)?(?:\.(?:\d+|\*))?(?:hh|ll|[hljztL])?[diuoxXfFeEgGaAcspn])|\\(?:[nrt\\"]|x[0-9a-fA-F]+|[0-7]{1,3})|\{[^{}]*\}')

SCHEMA = {"type":"object","properties":{"translation":{"type":"string"}},"required":["translation"],"additionalProperties":False}
MARKER = re.compile(r"ZXQ[0-9]+QXZ")

def protect(source):
    if MARKER.search(source):
        raise ValueError("Reserved marker in source")
    tokens=[]
    def sub(match):
        tokens.append(match.group())
        return f"ZXQ{len(tokens)-1}QXZ"
    return TOKEN.sub(sub,source),tokens

def restore(text,tokens):
    expected=[f"ZXQ{i}QXZ" for i in range(len(tokens))]
    if MARKER.findall(text)!=expected:
        raise ValueError("Missing, repeated or reordered protected markers")
    return MARKER.sub(lambda m:tokens[int(m.group()[3:-3])],text)

def validate(source,result,max_chars):
    if not isinstance(result,str):
        raise ValueError("Invalid model response")
    result="".join(c for c in unicodedata.normalize("NFKD",result) if not unicodedata.combining(c)).strip()
    if "->" in result and "->" not in source:raise ValueError("Unexpected translation explanation")
    if not result.strip() or not result.isascii() or any(ord(c)<32 or ord(c)==127 for c in result):
        raise ValueError("Invalid display text")
    if TOKEN.findall(source)!=TOKEN.findall(result):
        raise ValueError("Changed placeholders or escapes")
    if max_chars is not None and len(result)>max_chars:
        raise ValueError("Text exceeds character limit")
    if result.strip().casefold()==source.strip().casefold() and re.search(r"[A-Za-z]{2,}",TOKEN.sub("",source)):
        raise ValueError("Unchanged text requires explicit glossary review")
    return result

def infer(payload):
    req=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=180) as response:
        obj=json.loads(json.load(response)["response"])
    if not isinstance(obj,dict) or set(obj)!={"translation"} or not isinstance(obj["translation"],str):
        raise ValueError("Invalid translation JSON schema")
    return obj["translation"]

def glossary_lookup(source,max_chars=None):
    value=json.loads((ROOT/"dictionary/cs.json").read_text()).get(source)
    if value is None:return None
    if value==source:
        if value.isascii() and all(32<=ord(c)<127 for c in value) and (max_chars is None or len(value)<=max_chars):return value
        return None
    try:return validate(source,value,max_chars)
    except ValueError:return None

def hybrid_translate(source,context="",max_chars=None):
    value=glossary_lookup(source,max_chars)
    return value if value is not None else translate(source,context,max_chars)

def translate(source: str, context: str = "", max_chars: int | None = None) -> str:
    masked,tokens=protect(source)
    glossary=json.loads((ROOT/"dictionary/cs.json").read_text())
    words=set(re.findall(r"[a-z]+",source.lower()))
    ranked=sorted(glossary,key=lambda k:(-len(words.intersection(re.findall(r"[a-z]+",k.lower()))),k))
    relevant={k:glossary[k] for k in ranked[:12] if words.intersection(re.findall(r"[a-z]+",k.lower()))}
    errors=[]
    for attempt in range(3):
        data={"source":masked,"context":context,"glossary":relevant,"max_chars_after_restoring_markers":max_chars}
        prompt="Translate English UI to natural Czech ASCII. Copy each ZXQnumberQXZ marker exactly once in original order. Never translate markers. Example: File ZXQ0QXZ saved -> Soubor ZXQ0QXZ ulozen. Return only JSON with translation. "
        if not tokens:prompt="Translate the English UI label to Czech ASCII. Return only the translated label in JSON, without examples or explanations. "
        if errors:prompt+="Previous response failed validation: "+errors[-1]+". Correct this error. "
        if max_chars is not None:prompt+=f"Maximum final length: {max_chars} characters. Use a short Czech label. "
        payload={"model":"donny-cz","stream":False,"format":SCHEMA,"prompt":prompt+json.dumps(data,ensure_ascii=False),"options":{"temperature":0,"seed":42+attempt,"num_predict":512}}
        try:
            return validate(source,restore(infer(payload),tokens),max_chars)
        except (ValueError,KeyError,TypeError,OSError) as exc:
            errors.append(str(exc))
    raise ValueError("Translation failed after 3 attempts: "+"; ".join(errors))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    parser.add_argument("--context", default="")
    parser.add_argument("--max-chars", type=int)
    args = parser.parse_args()
    print(translate(args.text, args.context, args.max_chars))
