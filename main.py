"""Seven-day direct demand forecasting, with historical rolling-origin evaluation."""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

def make_demo():
    rng=np.random.default_rng(42)
    dates=pd.date_range("2024-01-01",periods=420)
    rows=[]
    for i in range(24):
        for t,date in enumerate(dates):
            level=4+i*.65
            mean=max(.2,level*(1+.23*np.sin(2*np.pi*t/7)+.15*np.sin(t/28))+.012*t)
            rows.append((f"SKU{i:02}",date,rng.poisson(mean)))
    return pd.DataFrame(rows,columns=["series","date","sales"])

def load_m5(path, limit=40):
    # Kaggle competition: sales_train_validation.csv + calendar.csv.
    sales=pd.read_csv(path/"sales_train_validation.csv").head(limit)
    cal=pd.read_csv(path/"calendar.csv",usecols=["d","date"])
    cols=[c for c in sales.columns if c.startswith("d_")]
    x=sales.melt(id_vars="id",value_vars=cols,var_name="d",value_name="sales")
    x=x.merge(cal,on="d",validate="many_to_one").rename(columns={"id":"series"})
    x["date"]=pd.to_datetime(x.date)
    return x[["series","date","sales"]]

def features(df):
    x=df.sort_values(["series","date"]).copy()
    assert not x.duplicated(["series","date"]).any() and x.sales.ge(0).all()
    assert x.groupby("series").date.diff().dropna().eq(pd.Timedelta(days=1)).all()
    g=x.groupby("series").sales
    for lag in [7,14,28]: x[f"lag{lag}"]=g.shift(lag)
    x["rolling28"]=g.transform(lambda s:s.shift(7).rolling(28).mean())
    x["dow"]=x.date.dt.dayofweek
    x["month"]=x.date.dt.month
    return x.dropna()

FEATURES=["lag7","lag14","lag28","rolling28","dow","month"]
def metrics(y,p):
    y,p=np.asarray(y),np.asarray(p)
    nz=y>0
    return {"mae":float(mean_absolute_error(y,p)), "wape_pct":float(100*np.abs(y-p).sum()/y.sum()) if y.sum() else None,"mape_pct_nonzero":float(100*np.mean(np.abs((y[nz]-p[nz])/y[nz]))) if nz.any() else None,"zero_actual_rows":int((~nz).sum())}

def run(data=None,out=Path("results"),engine="sklearn"):
    out.mkdir(parents=True,exist_ok=True)
    x=features(load_m5(data) if data else make_demo())
    end=x.date.max()
    results=[]; preds=[]
    for cutoff in [end-pd.Timedelta(days=d) for d in (28,21,14,7)]:
        tr=x[x.date<=cutoff]; te=x[x.date.between(cutoff+pd.Timedelta(days=1),cutoff+pd.Timedelta(days=7))].copy()
        assert len(tr)>0 and len(te)>0 and (te.date-pd.Timedelta(days=7)<=cutoff).all()
        if engine=="xgboost":
            from xgboost import XGBRegressor
            model=XGBRegressor(n_estimators=150,max_depth=4,learning_rate=.07,random_state=42,n_jobs=2)
        elif engine=="lightgbm":
            from lightgbm import LGBMRegressor
            model=LGBMRegressor(n_estimators=150,learning_rate=.07,random_state=42,n_jobs=2,verbosity=-1)
        else: model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=15,random_state=42)
        model.fit(tr[FEATURES],tr.sales)
        te["prediction"]=model.predict(te[FEATURES]).clip(0); te["baseline"]=te.lag7; te["cutoff"]=cutoff
        for name,col in [("seasonal_naive","baseline"),(engine,"prediction")]:
            results.append({"cutoff":str(cutoff.date()),"model":name,**metrics(te.sales,te[col])})
        preds.append(te)
    p=pd.concat(preds); p.to_csv(out/"predictions.csv",index=False)
    summary={"data":"M5 public subset" if data else "synthetic demo","engine":engine,"folds":results,"overall":{k:metrics(p.sales,p[v]) for k,v in [("baseline","baseline"),("model","prediction")]}}
    (out/"metrics.json").write_text(json.dumps(summary,indent=2))
    z=p.groupby("date")[["sales","prediction","baseline"]].sum()
    z.plot(figsize=(10,4),title="Daily demand across evaluated series"); plt.ylabel("Units"); plt.tight_layout(); plt.savefig(out/"forecast.png"); plt.close()
    print(json.dumps(summary["overall"],indent=2)); return summary

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--data",type=Path); ap.add_argument("--out",type=Path,default=Path("results")); ap.add_argument("--engine",choices=["sklearn","xgboost","lightgbm"],default="sklearn"); a=ap.parse_args(); run(a.data,a.out,a.engine)
