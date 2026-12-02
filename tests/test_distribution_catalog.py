import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from distribution_catalog import generate
class CatalogTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(generate([],{}),{"schema_version":1,"applications":[]})
    def test_unapproved(self):
        row=dict(id="demo",repository="owner/app",revision="a"*40,sha256="b"*64,sdk_sha256="c"*64,api_version="1.0",firmware="v1",license="MIT",target="f7")
        with self.assertRaises(ValueError):generate([row],{})
