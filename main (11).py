"""Synthetic FMCG KPI warehouse, grain-aware SQL and automated dashboard exports."""
import argparse,json,sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def run(out=Path("results")):
    out.mkdir(parents=True,exist_ok=True);r=np.random.default_rng(42)
    sales=[];staff=[]
    for month in pd.period_range("2025-01",periods=12,freq="M").astype(str):
        for reg in ["North","Central","South"]:
            for i in range(40):
                rev=round(float(r.lognormal(8, .5)),2); sales.append((month,reg,f"{month}-{reg}-{i}",rev,round(rev*r.uniform(.55,.83),2)))
            for j in range(25):
                h=int(r.integers(140,181));staff.append((month,reg,f"{reg}-E{j}",h,int(r.integers(0,17))))
    s=pd.DataFrame(sales,columns=["month","region","transaction_id","revenue","cost"])
    w=pd.DataFrame(staff,columns=["month","region","employee_id","hours","absent_hours"])
    assert s.transaction_id.is_unique and not w.duplicated(["month","employee_id"]).any()
    assert s.cost.le(s.revenue).all() and w.absent_hours.le(w.hours).all()
    with sqlite3.connect(":memory:") as con:
        s.to_sql("sales",con,index=False);w.to_sql("workforce",con,index=False)
        con.executescript((Path(__file__).parent/"queries.sql").read_text())
        k=pd.read_sql_query("SELECT * FROM kpi_monthly ORDER BY month,region",con)
    assert len(k)==36 and np.isclose(k.revenue.sum(),s.revenue.sum()) and k.headcount.sum()==len(w)
    k.to_csv(out/"kpi_monthly.csv",index=False);s.to_csv(out/"sales_demo.csv",index=False);w.to_csv(out/"workforce_demo.csv",index=False)
    monthly=k.groupby("month")[["revenue","gross_profit","hours","absent_hours","headcount"]].sum()
    monthly["gross_margin"]=monthly.gross_profit/monthly.revenue
    monthly["absence_rate"]=monthly.absent_hours/monthly.hours
    monthly["revenue_per_employee"]=monthly.revenue/monthly.headcount
    fig,ax=plt.subplots(2,2,figsize=(11,7))
    for a,col,title in zip(ax.ravel(),["revenue","gross_margin","absence_rate","revenue_per_employee"],["Revenue","Gross margin","Absence rate","Revenue per employee"]):
        monthly[col].plot(ax=a,marker="o",title=title);a.tick_params(axis="x",rotation=45)
    fig.tight_layout();fig.savefig(out/"dashboard.png");plt.close(fig)
    report={"data":"synthetic FMCG","sales_rows":len(s),"employee_month_rows":len(w),"kpi_rows":len(k),"revenue":float(s.revenue.sum()),"gross_margin":float((s.revenue-s.cost).sum()/s.revenue.sum()),"absence_rate":float(w.absent_hours.sum()/w.hours.sum()),"reconciliation":"passed"}
    (out/"metrics.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));return report
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,default=Path("results"));run(a.parse_args().out)
