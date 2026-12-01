import json,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from ufbt_setup import normalize
class SetupTests(unittest.TestCase):
    def test_exact_branding(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"current"/"sdk.opts";p.parent.mkdir()
            p.write_text(json.dumps({"cc_args":"-O2 -DFW_ORIGIN_DONNY BOY -g","cpp_args":["-DFW_ORIGIN_DONNY","BOY","-DOTHER"]}))
            self.assertEqual(normalize(d)["changes"],2)
            self.assertEqual(json.loads(p.read_text())["cc_args"],"-O2 -DFW_ORIGIN_DONNY_BOY -g")
            self.assertEqual(normalize(d)["changes"],0)
