"""As-of customer snapshots, future 90-day repeat purchase and temporal holdout."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,precision_recall_curve
FEATURES=["recency","frequency","monetary","avg_order_value"]
def demo():
    rng=np.random.default_rng(42); rows=[]
    start=pd.Timestamp("2017-01-01")
    for i in range(2200):
        rate=rng.gamma(1.8,0.6); first=rng.integers(0,350)
        for t in range(first,730):
            if rng.random()<rate/100: rows.append((f"C{i:04}",start+pd.Timedelta(days=t),round(rng.lognormal(4.2,.6),2)))
    return pd.DataFrame(rows,columns=["customer","date","amount"])
def load_olist(p):
    orders=pd.read_csv(p/"olist_orders_dataset.csv",usecols=["order_id","customer_id","order_purchase_timestamp","order_status"])
    cust=pd.read_csv(p/"olist_customers_dataset.csv",usecols=["customer_id","customer_unique_id"])
    payments=pd.read_csv(p/"olist_order_payments_dataset.csv").groupby("order_id",as_index=False).payment_value.sum()
    # Aggregate payments before joining to prevent duplicate transactions.
    x=orders.merge(cust,on="customer_id",validate="many_to_one").merge(payments,on="order_id",validate="one_to_one")
    return pd.DataFrame({"customer":x.customer_unique_id,"date":pd.to_datetime(x.order_purchase_timestamp).dt.normalize(),"amount":x.payment_value})
def snapshot(x,cutoff,h=90):
    history=x[x.date<=cutoff]
    future=x[(x.date>cutoff)&(x.date<=cutoff+pd.Timedelta(days=h))]
    f=history.groupby("customer").agg(last=("date","max"),frequency=("date","size"),monetary=("amount","sum"))
    f["recency"]=(cutoff-f["last"]).dt.days
    f["avg_order_value"]=f.monetary/f.frequency
    f["target"]=f.index.isin(future.customer).astype(int); f["cutoff"]=cutoff
    return f.reset_index()
def run(data=None,out=Path("results")):
    out.mkdir(parents=True,exist_ok=True); x=load_olist(data) if data else demo()
    assert x.amount.ge(0).all() and not x[["customer","date","amount"]].isna().any().any()
    end=x.date.max(); cuts=[end-pd.Timedelta(days=n) for n in (360,270,180,90)]
    train=pd.concat([snapshot(x,c) for c in cuts[:3]],ignore_index=True); test=snapshot(x,cuts[-1])
    assert train.cutoff.max()+pd.Timedelta(days=90)<=test.cutoff.min()
    model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42))
    model.fit(train[FEATURES],train.target); p=model.predict_proba(test[FEATURES])[:,1]
    # Exact interventional linear SHAP on logistic log-odds scale, using training mean as reference.
    scaler,lr=model.steps[0][1],model.steps[1][1]
    contributions=(scaler.transform(test[FEATURES])-scaler.transform(train[FEATURES]).mean(axis=0))*lr.coef_[0]
    base=float(lr.decision_function(scaler.transform(train[FEATURES])).mean())
    assert np.allclose(base+contributions.sum(axis=1),model.decision_function(test[FEATURES]))
    attr=pd.DataFrame(contributions,columns=FEATURES); attr.insert(0,"customer",test.customer); attr.to_csv(out/"linear_shap_logodds.csv",index=False)
    top=np.argsort(-p)[:max(1,len(p)//10)]
    report={"data":"Olist public data" if data else "synthetic demo","train_rows":len(train),"test_rows":len(test),"test_cutoff":str(cuts[-1].date()),"positive_rate":float(test.target.mean()),"roc_auc":float(roc_auc_score(test.target,p)),"average_precision":float(average_precision_score(test.target,p)),"brier":float(brier_score_loss(test.target,p)),"precision_top_10pct":float(test.target.iloc[top].mean()),"shap_mean_abs_logodds":dict(zip(FEATURES,np.abs(contributions).mean(axis=0).tolist()))}
    (out/"metrics.json").write_text(json.dumps(report,indent=2)); test.assign(probability=p).to_csv(out/"scores.csv",index=False)
    joblib.dump(model,out/"model.joblib")
    pr,re,_=precision_recall_curve(test.target,p); plt.plot(re,pr,label="Logistic model"); plt.axhline(test.target.mean(),ls="--",label="Prevalence"); plt.xlabel("Recall");plt.ylabel("Precision");plt.legend();plt.tight_layout();plt.savefig(out/"precision_recall.png");plt.close()
    print(json.dumps(report,indent=2)); return report
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--data",type=Path);ap.add_argument("--out",type=Path,default=Path("results"));a=ap.parse_args();run(a.data,a.out)
