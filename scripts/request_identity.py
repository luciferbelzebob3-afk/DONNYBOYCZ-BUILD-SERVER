import hashlib,json
def identity(row,sdk):
    return hashlib.sha256(json.dumps([row["repository"].lower(),row.get("sha",row.get("revision")),row.get("subdir","."),sdk,"cs"],separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
