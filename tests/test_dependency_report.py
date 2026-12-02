import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dependency_resolver import report
class DependencyTest(unittest.TestCase):
    def test_classification(self):
        with tempfile.TemporaryDirectory() as tmp:
            app=Path(tmp)/"app";sdk=Path(tmp)/"sdk"
            app.mkdir();sdk.mkdir();(sdk/"nested").mkdir()
            (app/"main.c").write_text('#include "local.h"\n#include <api.h>\n#include <other.h>\n#include <missing.h>\n')
            (app/"local.h").touch();(sdk/"api.h").touch();(sdk/"nested/other.h").touch()
            self.assertEqual(report(app,sdk)["counts"],{"app":1,"sdk":1,"candidate_only":1,"unresolved":1})
    def test_external_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);app=root/"app";sdk=root/"sdk";app.mkdir();sdk.mkdir()
            with self.assertRaises(ValueError):report(app,sdk,[root])
