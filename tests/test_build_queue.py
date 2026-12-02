import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from build_queue import reconcile,batch,record
class QueueTest(unittest.TestCase):
    def test_revision_and_policy(self):
        app=dict(repository="owner/app",sha="a"*40,subdir=".",source="official")
        policy="b"*64
        state=reconcile({"applications":[app,app]}, {},policy)
        self.assertEqual(len(batch(state,12)),1)
        key=state["active"][0]
        record(state,key,dict(queue_id=key,policy=policy,status="trial_passed",run_id=1,fap_sha256="c"*64))
        self.assertEqual(batch(reconcile({"applications":[app]},state,policy),12),[])
        self.assertEqual(len(batch(reconcile({"applications":[app]},state,"d"*64),12)),1)
        self.assertFalse(state["entries"][key]["publication_allowed"])
    def test_bad_receipt(self):
        state=reconcile({"applications":[dict(repository="a/b",sha="a"*40,subdir=".")]},{},"b"*64)
        with self.assertRaises(ValueError):record(state,state["active"][0],{})
