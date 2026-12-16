"""Point-in-time 90-day repeat-order propensity. Synthetic demo or user-provided Olist."""
from __future__ import annotations
import argparse
from pathlib import Path
import sqlite3
import math
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, precision_recall_curve

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["recency", "tenure", "frequency", "orders_30d", "orders_90d"]
HORIZON = 90


def validate_events(events):
    e = events[["order_id", "customer", "purchase_date"]].copy()
    e["purchase_date"] = pd.to_datetime(e.purchase_date, errors="raise").dt.normalize()
    if e.empty or e.isna().any().any() or e.order_id.duplicated().any():
        raise ValueError("Missing/duplicate order key, customer or purchase date")
    return e.sort_values(["purchase_date", "order_id"]).reset_index(drop=True)


def synthetic(seed=42, n=11000):
    """Fictional orders with heterogeneous repeat behavior; latent type never used as a feature."""
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2017-01-01")
    end = pd.Timestamp("2018-10-01")
    events = []
    for i in range(n):
        customer = f"C{i:06d}"
        day = start + pd.Timedelta(days=int(rng.integers(0, (end-start).days)))
        # 55% one-time, 30% sporadic repeat, 15% frequent; not a real Olist distribution.
        kind = rng.choice([0, 1, 2], p=[.55, .30, .15])
        end_activity = min(end, day + pd.Timedelta(days=int(rng.integers(120, 750))))
        while day < end_activity:
            events.append((f"O{len(events):07d}", customer, day))
            if kind == 0 or rng.random() < (.34 if kind == 1 else .07):
                break
            day += pd.Timedelta(days=max(1, int(rng.exponential(100 if kind == 1 else 32))))
    return validate_events(pd.DataFrame(events, columns=["order_id", "customer", "purchase_date"])), end


def load_olist(directory):
    """Order-creation target; no final status, reviews or untimestamped payments as features."""
    directory = Path(directory)
    orders = pd.read_csv(directory/"olist_orders_dataset.csv",
                         usecols=["order_id", "customer_id", "order_purchase_timestamp"])
    customers = pd.read_csv(directory/"olist_customers_dataset.csv",
                            usecols=["customer_id", "customer_unique_id"])
    if customers.customer_id.duplicated().any() or orders.order_id.duplicated().any():
        raise ValueError("Duplicate customer/order key")
    joined = orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
    return validate_events(joined.rename(columns={
        "customer_unique_id":"customer", "order_purchase_timestamp":"purchase_date"}))


def snapshot(events, cutoff):
    c = pd.Timestamp(cutoff).normalize()
    hist = events[events.purchase_date < c].copy()
    hist["last30"] = hist.purchase_date >= c-pd.Timedelta(days=30)
    hist["last90"] = hist.purchase_date >= c-pd.Timedelta(days=90)
    result = hist.groupby("customer").agg(last=("purchase_date","max"),
                first=("purchase_date","min"), frequency=("order_id","size"),
                orders_30d=("last30","sum"), orders_90d=("last90","sum")).reset_index()
    result["recency"] = (c-result["last"]).dt.days
    result["tenure"] = (c-result["first"]).dt.days
    future = events[(events.purchase_date >= c)&(events.purchase_date < c+pd.Timedelta(days=HORIZON))]
    result["repeat_90d"] = result.customer.isin(future.customer).astype(int)
    result["cutoff"] = c
    return result[["customer","cutoff"]+FEATURES+["repeat_90d"]].sort_values("customer").reset_index(drop=True)


def sql_snapshot(events, cutoff):
    e = events.copy()
    e["purchase_date"] = e.purchase_date.dt.strftime("%Y-%m-%d")
    with sqlite3.connect(":memory:") as con:
        e.to_sql("order_events", con, index=False)
        result = pd.read_sql_query((ROOT/"sql"/"snapshot.sql").read_text(), con,
                                   params={"cutoff":pd.Timestamp(cutoff).strftime("%Y-%m-%d")})
    return result


def build_splits(events, observation_end):
    end = pd.Timestamp(observation_end).normalize()
    if end > events.purchase_date.max() + pd.Timedelta(days=1):
        raise ValueError("Observation end exceeds latest observed event + one day")
    # Explicit end is exclusive and should reflect source coverage, not inferred data completeness.
    events = events[events.purchase_date < end]
    cutoffs = [end-pd.Timedelta(days=HORIZON*k) for k in range(5,0,-1)]
    if (cutoffs[0]-events.purchase_date.min()).days < 90:
        raise ValueError("Need at least 90 days history before the first cutoff and five complete windows")
    frames = []
    for i,c in enumerate(cutoffs):
        p = snapshot(events,c)
        q = sql_snapshot(events,c)
        pd.testing.assert_frame_equal(p.drop(columns="cutoff").reset_index(drop=True),
                                     q[p.drop(columns="cutoff").columns],check_dtype=False)
        p["split"] = "train" if i < 3 else ("validation" if i == 3 else "test")
        frames.append(p)
    return pd.concat(frames,ignore_index=True)


def score(y, prob, customer):
    y, prob = np.asarray(y), np.asarray(prob)
    if len(np.unique(y)) != 2:
        raise ValueError("Both outcome classes required in evaluation")
    k = max(1, math.ceil(.2*len(y)))
    idx = np.lexsort((np.asarray(customer), -prob))[:k]
    precision = y[idx].mean()
    prevalence = y.mean()
    return dict(rows=len(y), positives=int(y.sum()), prevalence=prevalence,
                roc_auc=roc_auc_score(y,prob), average_precision=average_precision_score(y,prob),
                brier=brier_score_loss(y,prob), top20_count=k, top20_precision=precision,
                top20_recall=y[idx].sum()/y.sum(), top20_lift=precision/prevalence)


def run(snapshots):
    train = snapshots[snapshots.split=="train"]
    val = snapshots[snapshots.split=="validation"]
    test = snapshots[snapshots.split=="test"]
    models = {
        "prevalence":DummyClassifier(strategy="prior"),
        "logistic":make_pipeline(StandardScaler(), LogisticRegression(max_iter=500,random_state=42)),
        "hist_gradient_boosting":HistGradientBoostingClassifier(max_iter=90,max_leaf_nodes=15,
                           learning_rate=.07,l2_regularization=1,early_stopping=False,random_state=42),
    }
    rows, preds, curves = [], [], []
    for name, model in models.items():
        model.fit(train[FEATURES],train.repeat_90d)
        for split,d in [("validation",val),("test",test)]:
            p = model.predict_proba(d[FEATURES])[:,1]
            rows.append({"model":name,"split":split,**score(d.repeat_90d,p,d.customer)})
            if split=="test":
                # Only anonymous synthetic identifiers are saved for demo; public mode writes aggregate metrics only.
                preds.append(d[["customer","cutoff","repeat_90d"]].assign(model=name,probability=p))
                precision,recall,_=precision_recall_curve(d.repeat_90d,p)
                curves.append(pd.DataFrame({"model":name,"precision":precision,"recall":recall}))
    table = pd.DataFrame(rows)
    chosen = table[(table.split=="validation") & (table.model!="prevalence")].sort_values(
        ["average_precision","model"],ascending=[False,True]).iloc[0].model
    table["chosen_on_validation"] = table.model.eq(chosen)
    return table,pd.concat(preds,ignore_index=True),pd.concat(curves,ignore_index=True),chosen


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--olist-dir",type=Path)
    parser.add_argument("--observation-end",help="Exclusive date; confirm extract completeness through previous day")
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    if args.olist_dir:
        if not args.observation_end:
            parser.error("Public data requires explicit --observation-end; verify source coverage")
        events,end=load_olist(args.olist_dir),pd.Timestamp(args.observation_end)
        out=args.out or ROOT/"reports/public_local"
        if out.resolve()==(ROOT/"reports/synthetic").resolve():
            parser.error("Public data must not overwrite synthetic report")
        source="OLIST USER-SUPPLIED; purchase-created order target, not actual delivered repurchase"
    else:
        events,end=synthetic()
        out=args.out or ROOT/"reports/synthetic"
        source="SYNTHETIC DEMO; not real Olist results"
    out.mkdir(parents=True,exist_ok=True)
    snapshots=build_splits(events,end)
    metrics,pred,curve,chosen=run(snapshots)
    metrics.to_csv(out/"model_metrics.csv",index=False)
    snapshots.groupby(["split","cutoff"]).repeat_90d.agg(["size","sum","mean"]).reset_index().to_csv(out/"cohort_summary.csv",index=False)
    curve.to_csv(out/"precision_recall_curve.csv",index=False)
    if not args.olist_dir:
        pred.to_csv(out/"predictions.csv",index=False)
    (out/"run_summary.txt").write_text(f"{source}\nOrder events: {len(events)}\nUnique customers: {events.customer.nunique()}\nObservation end (exclusive): {end.date()}\nSelected on validation AP: {chosen}\n",encoding="utf-8")
    print((out/"run_summary.txt").read_text())
    print(metrics.round(4).to_string(index=False))


if __name__=="__main__":
    main()
