import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from .audit_nq_i06 import read_days


class StreamTests(unittest.TestCase):
    def test_empty_and_cross_chunk_objects(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'synthetic.json';p.write_text('[]',encoding='utf-8');self.assertEqual(list(read_days(p)),[])
            data=[dict(day='a',payload='x'*1100000),dict(day='b',nested=[1,None,True])]
            p.write_text(json.dumps(data,indent=2),encoding='utf-8');self.assertEqual(list(read_days(p)),data)


if __name__=='__main__':unittest.main()
