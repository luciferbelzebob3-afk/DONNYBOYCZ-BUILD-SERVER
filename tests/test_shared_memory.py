import sys,unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"translator"))
from shared_memory import FirmwareMemory,slot
class SharedMemoryTest(unittest.TestCase):
    def test_inventory(self):
        meta=json.loads((ROOT/"memory/firmware-index.json").read_text())
        self.assertEqual(sum(len(json.loads((ROOT/p).read_text())) for p in meta["files"]),meta["entries"])
        self.assertTrue(FirmwareMemory(ROOT).index)
    def test_slot(self):
        self.assertEqual(slot("x ; popup_set_header ( popup , <TEXT> , 64"),("popup_set_header",1))
        self.assertIsNone(slot("x ; popup_set_header ( <TEXT> , 64"))
    def test_lookup(self):
        m=FirmwareMemory.__new__(FirmwareMemory)
        m.index={("Settings","popup_set_header",1):{"Nastaveni"}}
        row=dict(source="Settings",decision="ui",reason="ast_direct_ui_argument",call="popup_set_header",argument=1,start=9000)
        self.assertEqual(m.lookup(row),"Nastaveni")
        self.assertIsNone(m.lookup(dict(row,argument=0)))
        self.assertIsNone(m.lookup(dict(row,decision="non_ui")))
        m.index[("Settings","popup_set_header",1)].add("Nastaveni menu")
        self.assertIsNone(m.lookup(row))
