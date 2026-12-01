import sys,unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"translator"))
from shared_memory import FirmwareMemory
class SharedMemoryTest(unittest.TestCase):
    def test_inventory(self):
        meta=json.loads((ROOT/"memory/firmware-index.json").read_text())
        self.assertEqual(sum(len(json.loads((ROOT/p).read_text())) for p in meta["files"]),meta["entries"])
        self.assertTrue(FirmwareMemory(ROOT).index)
    def test_non_ui(self):
        self.assertIsNone(FirmwareMemory(ROOT).lookup({"decision":"technical"}))
