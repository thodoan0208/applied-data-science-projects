"""Generate synthetic decision dashboard from saved reports; no real customer identities."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/"reports/synthetic"
metrics=pd.read_csv(out/"model_metrics.csv")
test=metrics[metrics.split.eq("test")].set_index("model")
curves=pd.read_csv(out/"precision_recall_curve.csv")
chosen=test[test.chosen_on_validation].index[0]
prev=test.loc[chosen,"prevalence"]
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False})
fig,ax=plt.subplots(1,2,figsize=(11.8,4.7),gridspec_kw={"width_ratios":[1,1.2]})
fig.patch.set_facecolor("#f5f8fa")
colors={"logistic":"#7d92a8","hist_gradient_boosting":"#087c79","prevalence":"#b2bac5"}
labels={"logistic":"Logistic","hist_gradient_boosting":"Gradient boosting","prevalence":"Prevalence baseline"}
ax[0].axhline(prev, color=colors["prevalence"], linestyle="--", label="Test prevalence reference")
for model in ["logistic","hist_gradient_boosting"]:
    d=curves[curves.model.eq(model)]
    ax[0].plot(d.recall,d.precision,label=labels[model],color=colors[model],linewidth=1.9)
ax[0].set(xlim=(0,1),ylim=(0,1.02),xlabel="Recall",ylabel="Precision")
ax[0].set_title("Holdout precision–recall",loc="left",fontweight="bold")
ax[0].legend(frameon=False,fontsize=8,loc="upper right")
vals=[prev,test.loc["logistic","top20_precision"],test.loc["hist_gradient_boosting","top20_precision"]]
bars=ax[1].bar(["Population","Logistic\ntop 20%","Gradient boosting\ntop 20%"],[100*x for x in vals],
               color=[colors["prevalence"],colors["logistic"],colors["hist_gradient_boosting"]])
ax[1].bar_label(bars,fmt="%.1f%%",padding=4)
ax[1].set_ylim(0,55)
ax[1].set_ylabel("Observed repeat-order rate (%)")
ax[1].set_title("Repeat-order propensity ranking",loc="left",fontweight="bold")
for a in ax:
    a.grid(axis="y",alpha=.2)
    a.set_axisbelow(True)
fig.suptitle("Repeat purchase prediction | temporal holdout",x=.05,ha="left",fontsize=17,fontweight="bold",color="#20384c")
fig.text(.05,.91,"Synthetic data · 90-day order creation outcome · propensity is not incremental treatment uplift",
         color="#53677b",fontsize=10)
fig.subplots_adjust(left=.09,right=.96,top=.78,bottom=.17,wspace=.32)
(ROOT/"assets").mkdir(exist_ok=True)
fig.savefig(ROOT/"assets"/"retention_dashboard.svg",facecolor=fig.get_facecolor(),bbox_inches="tight")
fig.savefig(ROOT/"assets"/"preview.png",facecolor=fig.get_facecolor(),bbox_inches="tight",dpi=110)
plt.close(fig)
