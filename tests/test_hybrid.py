import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from model import hybrid_translate,glossary_lookup
class HybridTest(unittest.TestCase):
    def test_dictionary_no_ai(self):
        with patch("model.translate",side_effect=AssertionError("AI called")):
            self.assertEqual(hybrid_translate("Battery: %u%%",max_chars=20),"Baterie: %u%%")
    def test_length(self):
        self.assertIsNone(glossary_lookup("Settings",2))
    def test_unknown(self):
        with patch("model.translate",return_value="Novy text") as fn:
            self.assertEqual(hybrid_translate("Unlisted phrase xyz"),"Novy text")
            fn.assert_called_once()
