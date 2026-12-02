"""Classify compiler diagnostics without inventing API replacements."""
import re
LOCATION=re.compile(r"^(.*?):(\d+)(?::(\d+))?:\s*(?:fatal )?error:\s*(.*)$")
PATTERNS=[
 ("missing_header",r"([A-Za-z0-9_./-]+\.h): No such file or directory"),
 ("implicit_function",r"implicit declaration of function [‘'\x60]([A-Za-z_]\w*)[’']"),
 ("unknown_type",r"unknown type name [‘'\x60]([A-Za-z_]\w*)[’']"),
 ("missing_member",r"has no member named [‘'\x60]([A-Za-z_]\w*)[’']"),
]
def diagnostics(log):
    result=[]
    for line in log.splitlines():
        m=LOCATION.match(line.strip())
        if not m:continue
        file,number,col,message=m.groups()
        kind="other";symbol=None
        for label,pattern in PATTERNS:
            match=re.search(pattern,message)
            if match:kind=label;symbol=match[1];break
        result.append(dict(file=file,line=int(number),column=int(col or 0),kind=kind,symbol=symbol,message=message,automatic_api_edit=False))
    return result
