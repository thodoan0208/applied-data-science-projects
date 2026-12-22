import tempfile
import unittest
from pathlib import Path
from src.data import build
from src.insightops import compare
from src.assistant import answer

class InsightOpsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"demo.db"
        build(self.db)
    def compare(self,metric="roas_7d",channel="All",windows=("2026-08-01","2026-08-07","2026-08-08","2026-08-14")):
        return compare(metric,*windows,channel,self.db)
    def test_comparison(self):
        r=self.compare()
        self.assertEqual(r["status"],"answered")
        a=answer("ROAS","2026-08-01","2026-08-07",db=self.db)["value"]
        b=answer("ROAS","2026-08-08","2026-08-14",db=self.db)["value"]
        self.assertAlmostEqual(r["absolute_change"],b-a)
        self.assertAlmostEqual(r["percent_change"],100*(b-a)/a)
        self.assertEqual(len(r["evidence"]),2)
    def test_immature(self):
        self.assertEqual(self.compare(windows=("2026-09-10","2026-09-16","2026-09-24","2026-09-30"))["status"],"abstained")
    def test_overlap(self):
        self.assertEqual(self.compare(windows=("2026-08-01","2026-08-07","2026-08-07","2026-08-13"))["status"],"abstained")
    def test_unequal(self):
        self.assertEqual(self.compare(windows=("2026-08-01","2026-08-07","2026-08-08","2026-08-15"))["status"],"abstained")
    def test_undefined(self):
        self.assertEqual(self.compare(channel="Organic")["status"],"abstained")
    def test_invalid_filter(self):
        self.assertEqual(self.compare(channel="not a channel")["status"],"abstained")
    def test_unknown_metric(self):
        self.assertEqual(self.compare(metric="DROP TABLE")["status"],"abstained")
