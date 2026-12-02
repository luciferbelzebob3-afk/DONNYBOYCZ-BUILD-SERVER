import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from porting_diagnostics import diagnostics
class DiagnosticTest(unittest.TestCase):
    def test_header(self):
        row=diagnostics("main.c:4:2: fatal error: old.h: No such file or directory")[0]
        self.assertEqual((row["kind"],row["symbol"],row["line"]),("missing_header","old.h",4))
        self.assertFalse(row["automatic_api_edit"])
