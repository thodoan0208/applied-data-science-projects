import unittest,importlib.util,os,json
from pathlib import Path
import numpy as np
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]
def load(folder,file="main.py"):
    spec=importlib.util.spec_from_file_location(folder.replace("-","_"),ROOT/folder/file)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class PortfolioTests(unittest.TestCase):
    def test_forecast_leakage_and_metrics(self):
        m=load("01-m5-demand-forecasting"); x=m.make_demo();f=m.features(x)
        row=f.iloc[0];orig=x[(x.series==row.series)&(x.date==row.date-m.pd.Timedelta(days=7))].sales.iloc[0]
        self.assertEqual(orig,row.lag7)
        self.assertAlmostEqual(m.metrics([0,2],[1,2])["wape_pct"],50)
        self.assertEqual(m.metrics([0,2],[1,2])["mape_pct_nonzero"],0)
    def test_customer_snapshot(self):
        m=load("02-olist-repeat-purchase");p=m.pd
        x=p.DataFrame({"customer":["a","a","a","b"],"date":p.to_datetime(["2024-01-01","2024-01-20","2024-04-05","2024-02-01"]),"amount":[20,30,90,10]})
        s=m.snapshot(x,p.Timestamp("2024-01-31")).set_index("customer")
        self.assertEqual(s.loc["a","monetary"],50);self.assertEqual(s.loc["a","target"],1);self.assertNotIn("b",s.index)
    def test_api(self):
        folder="02-olist-repeat-purchase";os.environ["MODEL_PATH"]=str(ROOT/folder/"results/model.joblib")
        app=load(folder,"api.py").app;c=TestClient(app)
        self.assertTrue(c.get("/health").json()["model_exists"])
        r=c.post("/predict",json={"recency":20,"frequency":3,"monetary":240,"avg_order_value":80})
        self.assertEqual(r.status_code,200);self.assertTrue(0<=r.json()["repeat_purchase_probability_90d"]<=1)
        self.assertEqual(c.post("/predict",json={"recency":-1,"frequency":3,"monetary":240,"avg_order_value":80}).status_code,422)
    def test_randomization_and_fmcg(self):
        m=load("03-ab-testing-uplift");x=m.demo();self.assertTrue(abs(x.treatment.mean()-.5)<.03)
        p=ROOT/"04-fmcg-kpi-analytics/results/metrics.json"; self.assertEqual(json.loads(p.read_text())["reconciliation"],"passed")
if __name__=="__main__": unittest.main()
