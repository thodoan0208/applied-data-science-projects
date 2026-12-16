"""Generate fictional app-acquisition cohorts; no user PII or external data."""
from pathlib import Path
from datetime import date, timedelta
import csv, sqlite3
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
START=date(2026,8,1)
END=date(2026,9,30)  # inclusive observation cutoff
MATURE_END=END-timedelta(days=7)
CHANNELS=("Google Ads","Meta Ads","TikTok Ads","Organic")
DB=ROOT/"data/analytics.db"

def generate(seed=42):
    rng=np.random.default_rng(seed)
    rows=[]
    for i in range((END-START).days+1):
        day=START+timedelta(days=i)
        for channel, volume, activation, retention, cost, arpu in [
            ("Google Ads",110,.68,.31,2.8,4.2),("Meta Ads",90,.58,.26,2.2,3.1),
            ("TikTok Ads",75,.49,.19,1.5,2.0),("Organic",95,.73,.35,0,4.8)]:
            acquired=int(rng.poisson(volume))
            activated=int(rng.binomial(acquired,activation))
            mature=day<=MATURE_END
            retained=int(rng.binomial(acquired,retention)) if mature else None
            net_cents=int(round(rng.gamma(max(acquired,1)*.7,arpu/.7)*100)) if mature and acquired else (0 if mature else None)
            spend_cents=max(0,int(round(acquired*cost*rng.uniform(.9,1.1)*100)))
            rows.append(dict(day=day.isoformat(),channel=channel,acquired=acquired,activated=activated,
                             retained_d7=retained,net_revenue_7d_cents=net_cents,spend_cents=spend_cents))
    return rows

def build(path=DB):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    rows=generate()
    with sqlite3.connect(path) as con:
        con.executescript("""DROP TABLE IF EXISTS cohort_daily;
        CREATE TABLE cohort_daily(day TEXT NOT NULL,channel TEXT NOT NULL,
          acquired INTEGER NOT NULL CHECK(acquired>=0),activated INTEGER NOT NULL CHECK(activated BETWEEN 0 AND acquired),
          retained_d7 INTEGER CHECK(retained_d7 BETWEEN 0 AND acquired),net_revenue_7d_cents INTEGER CHECK(net_revenue_7d_cents>=0),
          spend_cents INTEGER NOT NULL CHECK(spend_cents>=0),PRIMARY KEY(day,channel));""")
        con.executemany("INSERT INTO cohort_daily VALUES (:day,:channel,:acquired,:activated,:retained_d7,:net_revenue_7d_cents,:spend_cents)",rows)
    csv_path=path.parent/"cohort_daily.csv"
    with csv_path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(f"Synthetic daily-channel rows: {len(rows)}; acquisitions: {sum(r['acquired'] for r in rows)}")
    return rows

if __name__=="__main__":
    build()
