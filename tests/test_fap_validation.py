import sys
import unittest
import struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from validate_fap import gnu_hash,check
class FapTest(unittest.TestCase):
    def test_hash(self):
        self.assertEqual(gnu_hash("abc"),193485963)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            check(b"bad",{},"88.27")
    def test_metadata_size(self):
        self.assertEqual(struct.calcsize("<IIIhHI32s?32s"),85)
