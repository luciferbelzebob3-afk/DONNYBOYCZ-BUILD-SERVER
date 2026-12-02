"""Reuse a verified SDK archive; never trust a cache without hashing."""
import hashlib,json,re,subprocess,sys
from pathlib import Path
def verified_archive(directory,temp,config):
    if directory is None:
        directory=temp/"verified-sdk"
        subprocess.run([sys.executable,str(Path(__file__).with_name("fetch_sdk.py")),str(directory)],check=True)
    receipt=json.loads((directory/"verified.json").read_text())
    digest=receipt["sdk_sha256"]
    if receipt["firmware"]!=config["firmware"] or not re.fullmatch("[a-f0-9]{64}",digest):
        raise ValueError("SDK receipt mismatch")
    archive=directory/"sdk.zip"
    if archive.is_symlink() or not archive.is_file() or archive.stat().st_size>256*1024*1024:
        raise ValueError("Invalid SDK archive")
    with archive.open("rb") as stream:
        actual=hashlib.file_digest(stream,"sha256").hexdigest()
    if actual!=digest:raise ValueError("SDK archive digest mismatch")
    return archive.resolve(),digest
