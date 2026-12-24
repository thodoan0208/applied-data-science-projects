import unittest
import tempfile
from pathlib import Path
from datetime import date,timedelta
import numpy as np
from model import FEATURES,generate,build_features,split,metrics,psi,run
class RiskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.y=generate();cls.df=build_features(cls.a,cls.y)
    def test_deterministic(self):
        a,y=generate()
        self.assertTrue(a.equals(self.a));self.assertTrue(y.equals(self.y))
    def test_maturity(self):
        f=build_features(self.a,self.y,"2024-06-01")
        self.assertLessEqual(date.fromisoformat(f.application_date.max())+timedelta(days=90),date(2024,6,1))
    def test_no_outcome_feature(self):
        self.assertNotIn("default_90d",FEATURES);self.assertNotIn("observed_date",FEATURES)
    def test_temporal_embargo(self):
        t,v,s=split(self.df)
        self.assertLess(date.fromisoformat(t.application_date.max())+timedelta(days=90),date.fromisoformat(v.application_date.min()))
        self.assertLess(date.fromisoformat(v.application_date.max())+timedelta(days=90),date.fromisoformat(s.application_date.min()))
        self.assertTrue(set(t.application_id).isdisjoint(s.application_id))
    def test_duplicate(self):
        a=self.a.copy();a.loc[1,"application_id"]=a.loc[0,"application_id"]
        with self.assertRaises(ValueError): build_features(a,self.y)
    def test_invalid_income(self):
        a=self.a.copy();a.loc[0,"monthly_income_vnd"]=0
        with self.assertRaises(ValueError): build_features(a,self.y)
    def test_metrics(self):
        m=metrics([0,0,1,1],[.1,.2,.8,.9])
        self.assertAlmostEqual(m["auc"],1);self.assertAlmostEqual(m["ks"],1);self.assertAlmostEqual(m["gini"],1)
    def test_psi(self):
        x=np.arange(100,dtype=float)
        self.assertAlmostEqual(psi(x,x),0);self.assertGreater(psi(x,x+100),0)
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as t:
            r=run(Path(t));self.assertTrue(r["synthetic"]);self.assertTrue(.5<r["test"]["auc"]<=1);self.assertTrue((Path(t)/"threshold_scenarios.csv").exists())
if __name__=="__main__":unittest.main()
