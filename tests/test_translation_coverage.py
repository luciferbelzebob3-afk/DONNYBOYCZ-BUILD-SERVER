import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"translator"))
from coverage import classify,contexts,summarize
class CoverageTest(unittest.TestCase):
    def test_arguments(self):
        text='dialog_message_set_buttons(d, "Back", "OK", "Next");'
        self.assertEqual(list(contexts(text).values()),[("dialog_message_set_buttons",1),("dialog_message_set_buttons",2),("dialog_message_set_buttons",3)])
    def test_unknown_stays_pending(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);text='const char* title = "Hello";';(root/"a.c").write_text(text)
            rows=[{"path":"a.c","start":text.index('"'),"source":"Hello"}]
            classify(root,rows)
            self.assertEqual(rows[0]["decision"],"pending")
            self.assertFalse(summarize(root,rows)["candidate_coverage_complete"])
