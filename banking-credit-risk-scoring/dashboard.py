from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
def render():
    p=ROOT/"reports";m=json.loads((p/"metrics.json").read_text())
    roc=pd.read_csv(p/"roc.csv");cal=pd.read_csv(p/"calibration.csv");mon=pd.read_csv(p/"monthly_monitoring.csv");drift=pd.read_csv(p/"drift.csv")
    plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold","svg.fonttype":"none"})
    fig,ax=plt.subplots(2,2,figsize=(12,7),layout="constrained",facecolor="#f5f8fb")
    fig.suptitle("CREDIT RISK MODEL LAB | Synthetic data only",fontsize=17,fontweight="bold",color="#17364d")
    ax[0,0].plot(roc.fpr,roc.tpr,color="#168c81",label=f"AUC {m['test']['auc']:.3f}");ax[0,0].plot([0,1],[0,1],"--",color="#999");ax[0,0].set(title="Held-out ROC curve",xlabel="False positive rate",ylabel="True positive rate");ax[0,0].legend()
    ax[0,1].plot(cal.mean_pd,cal.observed_rate,"o-",color="#168c81");upper=max(cal.max())*1.1;ax[0,1].plot([0,upper],[0,upper],"--",color="#999");ax[0,1].set(title="Probability reliability",xlabel="Mean predicted probability",ylabel="Observed event rate")
    ax[1,0].plot(mon.month,mon.mean_pd*100,"o-",label="Mean predicted",color="#168c81");ax[1,0].plot(mon.month,mon.observed_rate*100,"o-",label="Observed",color="#d28e35");ax[1,0].tick_params(axis="x",rotation=20);ax[1,0].set(title="Test cohort monitoring",ylabel="Event rate (%)");ax[1,0].legend()
    drift=drift.sort_values("psi");ax[1,1].barh(drift.feature,drift.psi,color="#597ea1");ax[1,1].set(title="Feature and score drift",xlabel="PSI (train vs test)")
    fig.savefig(p/"dashboard.svg",bbox_inches="tight");plt.close(fig)
if __name__=="__main__":render()
