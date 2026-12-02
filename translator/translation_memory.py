"""Context-keyed local translation proposals; never grants release approval."""
import hashlib,json
from pathlib import Path
from model import TOKEN
def digest(x):return hashlib.sha256(x).hexdigest()
class Memory:
    def __init__(self,path,root):
        self.path=path
        self.policy=digest(b"".join((root/p).read_bytes() for p in ("dictionary/cs.json","config/translation.json","models/Modelfile","translator/model.py","translator/coverage.py","translator/dataflow.py","translator/syntax_analysis.py","translator/requirements.txt","translator/marian.py","translator/dual_model.py","translator/requirements-marian.txt","translator/shared_memory.py","translator/pixel_validation.py","translator/font_metrics.py")))
        self.rows={}
        shared=root/"memory/apps.json"
        if shared.is_file():
            data=json.loads(shared.read_text())
            if data.get("policy")==self.policy:self.rows.update(data.get("entries",{}))
        if path.is_file():
            data=json.loads(path.read_text())
            if data.get("policy")==self.policy:self.rows.update(data.get("entries",{}))
    def key(self,row):
        return digest(json.dumps([row["source"],row["context"],row.get("reason"),row.get("max_chars")],ensure_ascii=False).encode())
    def restore(self,row):
        v=self.rows.get(self.key(row))
        if isinstance(v,str) and v.isascii() and TOKEN.findall(v)==TOKEN.findall(row["source"]):
            row.update(candidate=v,second_candidate=v,review="agreement",origin="memory")
    def record(self,row):
        if row.get("approved") and row.get("origin") not in {"glossary","firmware_memory"}:
            self.rows[self.key(row)]=row["candidate"]
    def save(self):
        temp=self.path.with_suffix(".tmp")
        temp.write_text(json.dumps({"policy":self.policy,"entries":self.rows},indent=2))
        temp.replace(self.path)
