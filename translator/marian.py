"""CPU-only English to Czech translation, loaded lazily."""
import re
from functools import lru_cache
MODEL="Helsinki-NLP/opus-mt-en-cs"
@lru_cache(maxsize=1)
def load():
    from transformers import MarianMTModel, MarianTokenizer
    tokenizer=MarianTokenizer.from_pretrained(MODEL)
    model=MarianMTModel.from_pretrained(MODEL,use_safetensors=False)
    model.eval()
    return tokenizer,model
def translate(source,context="",max_chars=None):
    from model import TOKEN,validate
    import torch
    tokenizer,model=load()
    def segment(text):
        if not re.search("[A-Za-z]",text):return text
        left=text[:len(text)-len(text.lstrip())]
        right=text[len(text.rstrip()):]
        inputs=tokenizer([text.strip()],return_tensors="pt",truncation=False)
        if inputs["input_ids"].shape[1]>256:raise ValueError("Marian input too long")
        with torch.inference_mode():
            output=model.generate(**inputs,max_new_tokens=128,num_beams=4,do_sample=False)
        return left+tokenizer.decode(output[0],skip_special_tokens=True)+right
    parts=[]
    pos=0
    for match in TOKEN.finditer(source):
        parts.extend([segment(source[pos:match.start()]),match.group()])
        pos=match.end()
    parts.append(segment(source[pos:]))
    return validate(source,"".join(parts),max_chars)
