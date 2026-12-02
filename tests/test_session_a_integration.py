import hashlib,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"translator"))
import automatic,dual_model
from pipeline import extract
from font_metrics import REV
class SessionA(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);src=base/"source";src.mkdir()
            path=src/"app.c"
            path.write_text('void f(void* m){submenu_set_header(m,"Settings");submenu_set_header(m,"Saving");submenu_set_header(m,"Custom label");open("config.txt");}')
            rows=extract(src)
            metrics=base/"fonts.json"
            metrics.write_text(json.dumps({"firmware_revision":REV,"fonts":{"FontPrimary":{chr(c):dict(advance=5,width=5,offset=0) for c in range(32,127)}}}))
            layout=base/"layout.json"
            layout.write_text(json.dumps({"firmware_revision":REV,"metrics_sha256":hashlib.sha256(metrics.read_bytes()).hexdigest(),"entries":[dict(path=r["path"],start=r["start"],source=r["source"],source_sha256=r["hash"],font="FontPrimary",max_pixels=35,review_reference="synthetic test") for r in rows if r["source"]=="Saving"]}))
            calls=[]
            def primary(s,c,l):
                calls.append(("marian",s))
                return {"Saving":"Uspora","Custom label":"Vlastni popis"}[s]
            def repair(s,c,l):
                calls.append(("qwen",s))
                return "Ukladam"
            def route(rows,prepare_repair=None):
                return dual_model.propose(rows,primary,repair)
            report=base/"report.json"
            with patch.object(automatic,"glossary_lookup",side_effect=lambda s,l:"Nastaveni" if s=="Settings" else None),patch.object(automatic.FirmwareMemory,"lookup",return_value=None),patch.object(automatic.Memory,"restore",return_value=None),patch.object(automatic,"propose",side_effect=route):
                automatic.main([str(src),str(report),"--trial","--font-metrics",str(metrics),"--layout-budgets",str(layout)])
            self.assertEqual(calls,[("marian","Saving"),("marian","Custom label"),("qwen","Saving")])
            self.assertIn('"Nastaveni"',path.read_text())
            self.assertIn('"Ukladam"',path.read_text())
            self.assertIn('"Vlastni popis"',path.read_text())
            self.assertIn('"config.txt"',path.read_text())
            coverage=json.loads((base/"report-coverage.json").read_text())
            self.assertFalse(coverage["publication_allowed"])
            self.assertFalse(coverage["full_pixel_coverage_verified"])
            self.assertEqual(coverage["pixel_status"]["fits"],1)
