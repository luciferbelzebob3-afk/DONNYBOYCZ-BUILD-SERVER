import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from publication_gate import evaluate,REQUIRED
class GateTest(unittest.TestCase):
    def test_missing(self):
        self.assertFalse(evaluate({"sha256":"a"*64,"sdk_sha256":"b"*64},{}, {})["review_complete"])
    def test_review_is_not_publication(self):
        m={"sha256":"a"*64,"sdk_sha256":"b"*64}
        a=dict(m,repository="owner/app",revision="c"*40,api_version="1.0",reviews={k:{"status":"passed","reference":"review"} for k in REQUIRED})
        result=evaluate(m,{"metadata_valid":True,"api_version":"1.0"},a)
        self.assertTrue(result["review_complete"])
        self.assertFalse(result["publication_allowed"])
