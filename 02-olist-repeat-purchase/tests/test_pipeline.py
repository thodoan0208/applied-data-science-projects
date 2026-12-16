import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from src.pipeline import (FEATURES, build_splits, load_olist, snapshot, sql_snapshot,
                          synthetic, validate_events, score, HORIZON)


def sample():
    return validate_events(pd.DataFrame([
        ("a","X","2018-01-01"),("b","X","2018-03-31"),
        ("c","X","2018-04-01"),("d","Y","2018-02-01"),
        ("e","Y","2018-06-30"),("f","Z","2018-04-02")],
        columns=["order_id","customer","purchase_date"]))


class PipelineTests(unittest.TestCase):
    def test_boundary_and_population(self):
        p=snapshot(sample(),"2018-04-01").set_index("customer")
        self.assertEqual(set(p.index),{"X","Y"})
        self.assertEqual(p.loc["X","frequency"],2)
        self.assertEqual(p.loc["X","recency"],1)
        self.assertEqual(p.loc["X","repeat_90d"],1)
        self.assertEqual(p.loc["Y","repeat_90d"],0) # June 30 is excluded from Apr1 +90

    def test_future_changes_do_not_affect_features(self):
        e=sample()
        changed=e[e.purchase_date < pd.Timestamp("2018-04-01")]
        a=snapshot(e,"2018-04-01")
        b=snapshot(changed,"2018-04-01")
        pd.testing.assert_frame_equal(a[FEATURES],b[FEATURES])
        self.assertNotEqual(a.repeat_90d.sum(),b.repeat_90d.sum())

    def test_sql_matches_pandas(self):
        a=snapshot(sample(),"2018-04-01").drop(columns="cutoff")
        b=sql_snapshot(sample(),"2018-04-01")
        pd.testing.assert_frame_equal(a,b[a.columns],check_dtype=False)

    def test_duplicates_rejected(self):
        e=sample()
        with self.assertRaises(ValueError):
            validate_events(pd.concat([e,e.iloc[:1]]))

    def test_null_customer_rejected(self):
        e=sample()
        e.loc[0,"customer"]=None
        with self.assertRaises(ValueError):
            validate_events(e)

    def test_public_loader_uses_unique_customer(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            pd.DataFrame({"order_id":["1","2"],"customer_id":["c1","c2"],
                          "order_purchase_timestamp":["2018-01-01","2018-02-01"]}).to_csv(p/"olist_orders_dataset.csv",index=False)
            pd.DataFrame({"customer_id":["c1","c2"],"customer_unique_id":["u1","u1"]}).to_csv(p/"olist_customers_dataset.csv",index=False)
            e=load_olist(p)
            self.assertEqual(e.customer.nunique(),1)
            self.assertEqual(len(e),2)

    def test_public_loader_unmatched_customer(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            pd.DataFrame({"order_id":["1"],"customer_id":["missing"],
                          "order_purchase_timestamp":["2018-01-01"]}).to_csv(p/"olist_orders_dataset.csv",index=False)
            pd.DataFrame({"customer_id":["c1"],"customer_unique_id":["u1"]}).to_csv(p/"olist_customers_dataset.csv",index=False)
            with self.assertRaises(ValueError):
                load_olist(p)

    def test_split_label_windows_do_not_overlap(self):
        e,end=synthetic(n=1000)
        s=build_splits(e,end)
        for old,new in [("train","validation"),("validation","test")]:
            self.assertLessEqual(s[s.split==old].cutoff.max()+pd.Timedelta(days=HORIZON),
                                 s[s.split==new].cutoff.min())
        self.assertLessEqual(s.cutoff.max()+pd.Timedelta(days=HORIZON),end)
        self.assertFalse(s.duplicated(["cutoff","customer"]).any())

    def test_observation_end_beyond_data_rejected(self):
        e=sample()
        with self.assertRaises(ValueError):
            build_splits(e,"2019-01-01")

    def test_score_and_tie_behavior(self):
        r=score([1,0,0,1,0],[.8,.8,.2,.2,.1],["A","B","C","D","E"])
        self.assertEqual(r["top20_count"],1)
        self.assertEqual(r["top20_precision"],1)
        self.assertAlmostEqual(r["top20_lift"],2.5)

    def test_label_not_feature(self):
        self.assertNotIn("repeat_90d",FEATURES)
        self.assertNotIn("customer",FEATURES)
        self.assertNotIn("cutoff",FEATURES)


if __name__=="__main__":
    unittest.main()
