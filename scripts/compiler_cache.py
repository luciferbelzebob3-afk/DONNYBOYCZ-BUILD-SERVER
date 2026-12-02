"""Seed uFBT in a trusted job before executing any third-party app."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
from sdk_reuse import verified_archive
def restore_seed(seed,dest,digest,target):
    meta=json.loads((seed/"identity.json").read_text())
    if meta!={"sdk":digest,"target":target,"ufbt":"0.2.6"}:raise ValueError("Compiler seed mismatch")
    # Tar preserves executable bits and symlinks; only trusted job creates this archive.
    archive=seed/"home.tar"
    if hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()!=(seed/"sha256").read_text().strip():raise ValueError("Seed checksum mismatch")
    dest.mkdir(parents=True,exist_ok=False)
    subprocess.run(["tar","-xf",str(archive.resolve()),"-C",str(dest)],check=True)
def main():
    sdk,seed=map(Path,sys.argv[1:])
    cfg=json.loads(Path("config/sdk.json").read_text())
    archive,digest=verified_archive(sdk,seed,cfg)
    identity={"sdk":digest,"target":cfg["target"],"ufbt":"0.2.6"}
    if (seed/"identity.json").exists():
        if json.loads((seed/"identity.json").read_text())!=identity:raise ValueError("Stale seed")
        with (seed/"home.tar").open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=(seed/"sha256").read_text().strip():raise ValueError("Corrupt seed")
        return
    seed.mkdir(parents=True,exist_ok=True)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        home=Path(tmp)/"ufbt"
        env=dict(os.environ,UFBT_HOME=str(home))
        subprocess.run(["ufbt","update","--hw-target",cfg["target"],"--local",str(archive)],env=env,check=True,timeout=600)
        subprocess.run(["tar","-cf",str((seed/"home.tar").resolve()),"-C",str(home),"."],check=True)
    with (seed/"home.tar").open("rb") as f:
        (seed/"sha256").write_text(hashlib.file_digest(f,"sha256").hexdigest())
    (seed/"identity.json").write_text(json.dumps(identity))
if __name__=="__main__":main()
