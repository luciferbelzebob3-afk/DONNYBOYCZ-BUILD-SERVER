"""Merge explicitly reviewed proposal files into durable app memory."""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"translator"))
from translation_memory import Memory
def main():
    p=argparse.ArgumentParser()
    p.add_argument("reports",nargs="+",type=Path)
    p.add_argument("--reviewed",action="store_true",required=True)
    a=p.parse_args()
    target=ROOT/"memory/apps.json"
    memory=Memory(target,ROOT)
    for path in a.reports:
        data=json.loads(path.read_text())
        if data.get("policy")!=memory.policy:raise ValueError("Policy mismatch")
        for key,value in data["entries"].items():
            if not re.fullmatch("[0-9a-f]{64}",key) or not isinstance(value,str) or not value.strip() or not value.isascii() or any(ord(c)<32 or ord(c)==127 for c in value):raise ValueError("Invalid proposal")
            if key in memory.rows and memory.rows[key]!=value:raise ValueError("Conflicting proposal")
            memory.rows[key]=value
    memory.save()
if __name__=="__main__":main()
