"""Randomised experiment with continuous KPI, CUPED and held-out uplift."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm,ttest_ind,chi2
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def demo():
    r=np.random.default_rng(42);n=16000
    tenure=r.uniform(0,24,n); activity=r.normal(size=n); pre=20+3*activity+r.normal(0,2,n)
    t=r.binomial(1,.5,n); tau=1.3+2*(activity>0)-2*(tenure>18)
    y=10+.7*pre+2*activity+t*tau+r.normal(0,4,n)
    return pd.DataFrame({"tenure":tenure,"activity":activity,"pre":pre,"treatment":t,"outcome":y,"true_effect":tau})
def diff(y,t):
    a=y[t==1];b=y[t==0]; delta=a.mean()-b.mean();se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b))
    return {"effect":float(delta),"ci95":[float(delta-1.96*se),float(delta+1.96*se)],"p_value":float(ttest_ind(a,b,equal_var=False).pvalue),"se":float(se)}
def run(out=Path("results")):
    out.mkdir(parents=True,exist_ok=True);x=demo()
    t=x.treatment.to_numpy();y=x.outcome.to_numpy();pre=x.pre.to_numpy()
    # Sample size per arm for continuous KPI (normal approximation, equal variance).
    sigma=6;mde=.5;n=int(np.ceil(2*(norm.ppf(.975)+norm.ppf(.8))**2*sigma**2/mde**2))
    theta=np.cov(y,pre,ddof=1)[0,1]/np.var(pre,ddof=1)
    adjusted=y-theta*(pre-pre.mean())
    srm=float(chi2.sf(((np.bincount(t)-len(t)/2)**2/(len(t)/2)).sum(),1))
    train,test=train_test_split(x,test_size=.30,random_state=42,stratify=x.treatment)
    feats=["tenure","activity","pre"]
    models=[]
    for tr in [0,1]:
        z=train[train.treatment==tr];m=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=12,random_state=42);m.fit(z[feats],z.outcome);models.append(m)
    test=test.assign(uplift=models[1].predict(test[feats])-models[0].predict(test[feats])).sort_values("uplift",ascending=False)
    # Inverse propensity weighted incremental outcome cumulative per test population.
    w=np.where(test.treatment==1,test.outcome/.5,-test.outcome/.5)
    gains=np.r_[0,np.cumsum(w)/len(test)]; frac=np.linspace(0,1,len(gains)); random=frac*gains[-1]
    qini=float(np.trapezoid(gains-random,frac) if hasattr(np,"trapezoid") else np.trapz(gains-random,frac))
    raw,cuped=diff(y,t),diff(adjusted,t)
    result={"data":"synthetic randomised experiment","sample_size_per_arm":n,"srm_p_value":srm,"raw":raw,"cuped":cuped,"theta":float(theta),"variance_reduction_se_squared_pct":float(100*(1-(cuped["se"]/raw["se"])**2)),"heldout_qini_area":qini,"synthetic_true_ate":float(x.true_effect.mean())}
    (out/"metrics.json").write_text(json.dumps(result,indent=2));test.to_csv(out/"heldout_uplift.csv",index=False)
    plt.plot(frac,gains,label="T-learner ranking");plt.plot(frac,random,"--",label="Random targeting");plt.xlabel("Fraction targeted");plt.ylabel("IPW cumulative gain per user");plt.legend();plt.tight_layout();plt.savefig(out/"uplift.png");plt.close();print(json.dumps(result,indent=2));return result
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,default=Path("results"));run(a.parse_args().out)
