import hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from sdk_reuse import verified_archive
class SDKReuseTest(unittest.TestCase):
    def test_digest(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);a=p/"sdk.zip";a.write_bytes(b"fixture")
            digest=hashlib.sha256(b"fixture").hexdigest()
            (p/"verified.json").write_text(json.dumps({"firmware":"v1","sdk_sha256":digest}))
            self.assertEqual(verified_archive(p,p,{"firmware":"v1"}),(a.resolve(),digest))
            a.write_bytes(b"changed")
            with self.assertRaises(ValueError):verified_archive(p,p,{"firmware":"v1"})
