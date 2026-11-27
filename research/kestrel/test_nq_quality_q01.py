import unittest
from .nq_quality_q01 import intersecting_dates

class QualityTests(unittest.TestCase):
    def test_half_open_boundaries(self):
        self.assertEqual(intersecting_dates('2020-06-29T00:00Z','2020-06-30T00:00Z'),[])
        self.assertEqual(intersecting_dates('2020-07-02T00:00Z','2020-07-03T00:00Z'),[])
        self.assertEqual(intersecting_dates('2020-06-30T22:00Z','2020-07-01T21:00Z'),['2020-06-30','2020-07-01'])

if __name__=='__main__':unittest.main()
