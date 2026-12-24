"""Educational synthetic credit-risk experiment; never use for real credit decisions."""
from pathlib import Path
import json
import sqlite3
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, roc_curve
from sklearn.calibration import calibration_curve

ROOT=Path(__file__).resolve().parent
FEATURES=["requested_vnd","monthly_income_vnd","existing_monthly_debt_vnd","loan_income_ratio","debt_income_ratio","history_months","prior_late_count","utilization"]
AS_OF="2026-04-01"
def generate(n=12000,seed=42):
    rng=np.random.default_rng(seed)
    days=rng.integers(0,730,n)
    dt=pd.to_datetime("2024-01-01")+pd.to_timedelta(days,unit="D")
    income=np.round(rng.lognormal(16.4,.45,n)/10000)*10000
    loan=np.round(income*rng.uniform(.5,10,n)/10000)*10000
    debt=np.round(income*rng.beta(2,5,n)/10000)*10000
    history=rng.integers(3,150,n)
    late=rng.poisson(.8,n)
    util=rng.beta(2,3,n)
    # Synthetic mechanism intentionally defines the signal; not empirical banking behavior.
    logit=-3.4+1.8*(debt/income)+.09*(loan/income)+.36*late+1.45*util-.009*history+.35*(days>=548)
    prob=1/(1+np.exp(-logit)); y=rng.binomial(1,prob)
    a=pd.DataFrame({"application_id":[f"APP{i:06}" for i in range(n)],"application_date":dt.strftime("%Y-%m-%d"),"requested_vnd":loan.astype(int),"monthly_income_vnd":income.astype(int),"existing_monthly_debt_vnd":debt.astype(int),"history_months":history,"prior_late_count":late,"utilization":util})
    labels=pd.DataFrame({"application_id":a.application_id,"observed_date":(dt+pd.Timedelta(days=90)).strftime("%Y-%m-%d"),"default_90d":y})
    return a,labels

def build_features(a,y,as_of=AS_OF):
    if a.application_id.duplicated().any() or y.application_id.duplicated().any(): raise ValueError("duplicate application ID")
    if set(a.application_id)!=set(y.application_id): raise ValueError("application/label mismatch")
    if (a.monthly_income_vnd<=0).any() or (a.requested_vnd<=0).any() or (a.existing_monthly_debt_vnd<0).any(): raise ValueError("invalid monetary inputs")
    with sqlite3.connect(":memory:") as con:
        a.to_sql("applications",con,index=False)
        y.to_sql("labels",con,index=False)
        frame=pd.read_sql_query((ROOT/"sql/features.sql").read_text(),con,params={"as_of":as_of})
    if frame[FEATURES].isna().any().any() or not frame.default_90d.isin([0,1]).all(): raise ValueError("invalid features/label")
    return frame

def split(df):
    # 90-day embargo between windows: train outcomes observable before validation,
    # validation outcomes observable before test. No random intermix or tuning on test.
    train=df[df.application_date<"2024-10-01"].copy()
    val=df[(df.application_date>="2025-01-01")&(df.application_date<"2025-04-01")].copy()
    test=df[df.application_date>="2025-07-01"].copy()
    for part in (train,val,test):
        if part.empty or part.default_90d.nunique()!=2: raise ValueError("both classes required in every split")
    return train,val,test

def metrics(y,p):
    fpr,tpr,_=roc_curve(y,p)
    auc=roc_auc_score(y,p)
    return {"auc":float(auc),"gini":float(2*auc-1),"ks":float(np.max(tpr-fpr)),"average_precision":float(average_precision_score(y,p)),"brier":float(brier_score_loss(y,p)),"observed_rate":float(np.mean(y)),"mean_pd":float(np.mean(p))}

def psi(ref,current,bins=10):
    edges=np.unique(np.quantile(ref,np.linspace(0,1,bins+1)))
    if len(edges)<2: return 0.0 if np.allclose(current,ref[0]) else None
    edges[0]=-np.inf;edges[-1]=np.inf
    a=np.maximum(np.histogram(ref,edges)[0]/len(ref),1e-6)
    b=np.maximum(np.histogram(current,edges)[0]/len(current),1e-6)
    a/=a.sum();b/=b.sum()
    return float(np.sum((b-a)*np.log(b/a)))

def run(out=ROOT/"reports"):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    df=build_features(*generate())
    train,val,test=split(df)
    x=lambda d:d[FEATURES]; y=lambda d:d.default_90d
    models={"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42)),
            "hist_gradient_boosting":HistGradientBoostingClassifier(max_iter=120,max_leaf_nodes=15,l2_regularization=1,random_state=42)}
    validation=[]
    for name,m in models.items():
        m.fit(x(train),y(train))
        validation.append({"model":name,**metrics(y(val),m.predict_proba(x(val))[:,1])})
    # predeclared criterion: highest validation AUC; no test selection.
    chosen=max(validation,key=lambda r:r["auc"])["model"];m=models[chosen]
    p_train=m.predict_proba(x(train))[:,1];p_test=m.predict_proba(x(test))[:,1]
    test_metrics=metrics(y(test),p_test)
    # predeclared score thresholds for synthetic monitoring scenarios, not credit policies.
    scored=test[["application_date","default_90d"]].copy()
    scored["pd"]=p_test;scored["month"]=scored.application_date.str[:7]
    monthly=scored.groupby("month").agg(applications=("pd","size"),observed_rate=("default_90d","mean"),mean_pd=("pd","mean")).reset_index()
    monthly.to_csv(out/"monthly_monitoring.csv",index=False)
    scenarios=[]
    for threshold in [.10,.20,.30]:
        flagged=p_test>=threshold
        scenarios.append({"threshold":threshold,"flagged_share":float(flagged.mean()),"event_capture":float((flagged & (y(test).to_numpy()==1)).sum()/y(test).sum()),"non_event_flag_share":float((flagged & (y(test).to_numpy()==0)).sum()/(y(test)==0).sum())})
    pd.DataFrame(scenarios).to_csv(out/"threshold_scenarios.csv",index=False)
    true,pred=calibration_curve(y(test),p_test,n_bins=8,strategy="quantile")
    pd.DataFrame({"mean_pd":pred,"observed_rate":true}).to_csv(out/"calibration.csv",index=False)
    fpr,tpr,_=roc_curve(y(test),p_test)
    pd.DataFrame({"fpr":fpr,"tpr":tpr}).to_csv(out/"roc.csv",index=False)
    # Score drift and feature drift relative to training.
    drift=[{"feature":c,"psi":psi(x(train)[c].to_numpy(),x(test)[c].to_numpy())} for c in FEATURES]
    drift.append({"feature":"predicted_pd","psi":psi(p_train,p_test)})
    pd.DataFrame(drift).to_csv(out/"drift.csv",index=False)
    pd.DataFrame(validation).to_csv(out/"validation_models.csv",index=False)
    result={"synthetic":True,"as_of":AS_OF,"train_rows":len(train),"validation_rows":len(val),"test_rows":len(test),"embargo_rows":len(df)-len(train)-len(val)-len(test),"selected_model":chosen,"test":test_metrics}
    (out/"metrics.json").write_text(json.dumps(result,indent=2))
    return result

if __name__=="__main__": print(json.dumps(run(),indent=2))
