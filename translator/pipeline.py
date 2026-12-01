"""Conservative translation chain. Human approval is required for source changes."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from model import translate, TOKEN

# Lexical candidates only, not a C parser. Comments are skipped.
LEX = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')
EXT = {".c", ".h", ".cpp", ".hpp", ".cc", ".fam"}

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def extract(root):
    rows = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix not in EXT or ".git" in path.relative_to(root).parts:
            continue
        text = path.read_bytes().decode("utf-8")
        for m in LEX.finditer(text):
            raw = m.group()
            if not raw.startswith('"') or not re.search(r'[A-Za-z]', raw):
                continue
            rows.append({"path": path.relative_to(root).as_posix(), "start": m.start(),
                         "end": m.end(), "hash": digest(text), "source": raw[1:-1],
                         "context": text[max(0,m.start()-120):m.end()+120],
                         "decision": "pending"})
    return rows

def propose(rows):
    for row in rows:
        if row["decision"] != "ui":
            continue
        source = row["source"]
        try:
            candidate = translate(source, row["context"])
            # Separate inference for review; never grants publication approval.
            second = translate(source, "Independent translation check: " + row["context"])
            row.update(candidate=candidate, second_candidate=second,
                       review="agreement" if candidate == second else "disagreement")
        except Exception as exc:
            row["review"] = "error"
            row["error"] = str(exc)
    return rows

def apply(root, rows):
    fresh = extract(root)
    key = lambda r: (r["path"],r["start"],r["end"],r["hash"],r["source"])
    if sorted(map(key, fresh)) != sorted(map(key, rows)):
        raise ValueError("Source inventory changed or incomplete")
    grouped = {}
    for row in rows:
        if row["decision"] == "non_ui":
            continue
        if row["decision"] != "ui" or row.get("approved") is not True:
            raise ValueError("Unreviewed source candidate")
        value = row["candidate"]
        if not value.isascii() or not value.strip() or any(ord(c)<32 for c in value) or TOKEN.findall(value)!=TOKEN.findall(row["source"]):
            raise ValueError("Invalid translation")
        # Reject unescaped quotes and unsupported escapes.
        if re.search(r'(?<!\\)"', value) or re.search(r'\\(?![nrt\\"0-7x])', value):
            raise ValueError("Unsafe C literal")
        if not re.fullmatch(r'(?:\\.|[^"\\\n])*', value):
            raise ValueError("Unsafe literal syntax")
        grouped.setdefault(row["path"], []).append(row)
    for name, changes in grouped.items():
        path = root / name
        text = path.read_bytes().decode("utf-8")
        for row in sorted(changes,key=lambda r:r["start"],reverse=True):
            text = text[:row["start"]] + '"' + row["candidate"] + '"' + text[row["end"]:]
        path.write_bytes(text.encode("utf-8"))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["extract","propose","apply"])
    p.add_argument("source", type=Path)
    p.add_argument("report", type=Path)
    a = p.parse_args()
    if a.stage == "extract":
        rows = extract(a.source)
    else:
        rows = json.loads(a.report.read_text())
        if a.stage == "propose":
            rows = propose(rows)
        else:
            apply(a.source, rows)
            return
    a.report.write_text(json.dumps(rows,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
