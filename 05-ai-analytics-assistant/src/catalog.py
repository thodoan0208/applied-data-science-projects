"""Approved semantic layer. SQL is constructed only from trusted static catalog expressions."""
from dataclasses import dataclass
from datetime import date
from src.data import START, END, MATURE_END, CHANNELS

@dataclass(frozen=True)
class Metric:
    title:str
    numerator:str
    denominator:str|None
    multiplier:float
    unit:str
    mature:bool=False
    paid:bool=False
    definition:str=""

CATALOG={
 "acquired_users":Metric("Acquired users","acquired",None,1,"users",definition="Count of simulated new users in selected acquisition cohorts."),
 "activation_rate":Metric("Day-0 activation rate","activated","acquired",1,"%",definition="Activated on acquisition day / acquired users."),
 "retention_d7":Metric("Day-7 retention","retained_d7","acquired",1,"%",mature=True,definition="Returned exactly on day 7 / all users in mature acquisition cohorts."),
 "net_revenue_7d":Metric("Seven-day net revenue","net_revenue_7d_cents",None,.01,"USD",mature=True,definition="Simulated net revenue within seven days after acquisition, grouped by acquisition date."),
 "cost_per_acquired":Metric("Cost per acquired user","spend_cents","acquired",.01,"USD",paid=True,definition="Paid acquisition spend / new users in paid cohorts; not paying-customer CAC."),
 "roas_7d":Metric("Seven-day cohort ROAS","net_revenue_7d_cents","spend_cents",1,"x",mature=True,paid=True,definition="Paid cohort 7-day net revenue / matched cohort spend; attribution proxy, not incremental ROAS."),
}

def plan(intent,start,end,channel):
    if intent not in CATALOG: raise ValueError("Unsupported metric")
    try: start,end=date.fromisoformat(start),date.fromisoformat(end)
    except (ValueError,TypeError): raise ValueError("Use valid YYYY-MM-DD dates")
    if start<START or end>END or end<start: raise ValueError(f"Dates must be in {START}–{END} and ordered")
    if channel not in ("All",*CHANNELS): raise ValueError("Choose an approved channel")
    m=CATALOG[intent]
    effective_end=min(end,MATURE_END) if m.mature else end
    sql=f"SELECT COUNT(*) AS matched_rows, COALESCE(SUM({m.numerator}),0) AS numerator, "
    sql+=f"COALESCE(SUM({m.denominator}),0) AS denominator " if m.denominator else "NULL AS denominator "
    sql+="FROM cohort_daily WHERE day BETWEEN ? AND ? AND (? = 'All' OR channel = ?)"
    if m.paid: sql+=" AND channel IN ('Google Ads','Meta Ads','TikTok Ads')"
    return m,sql,(start.isoformat(),effective_end.isoformat(),channel,channel),effective_end.isoformat()
