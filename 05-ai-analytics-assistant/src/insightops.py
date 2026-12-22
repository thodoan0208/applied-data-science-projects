"""InsightOps V0.1: deterministic typed comparison workflow (no LLM)."""
import argparse
import json
from datetime import date
from src.assistant import answer
from src.catalog import CATALOG
from src.data import DB, MATURE_END

QUESTIONS = {"acquired_users":"How many new users?", "activation_rate":"activation rate",
             "retention_d7":"D7 retention", "net_revenue_7d":"net revenue",
             "cost_per_acquired":"cost per acquired user", "roas_7d":"ROAS"}

def compare(metric, previous_start, previous_end, current_start, current_end, channel="All", db=DB):
    """Compare two non-overlapping equal-length complete acquisition-cohort windows."""
    try:
        if metric not in CATALOG:
            raise ValueError("Unsupported metric")
        a,b,c,d = map(date.fromisoformat, (previous_start, previous_end, current_start, current_end))
        if not a <= b < c <= d or b-a != d-c:
            raise ValueError("Choose equal-length ordered, non-overlapping windows")
        if CATALOG[metric].mature and d > MATURE_END:
            raise ValueError("Choose fully mature windows for day-7 metrics")
    except (ValueError, TypeError) as exc:
        return {"status":"abstained", "reason":str(exc), "steps":[]}
    evidence = [answer(QUESTIONS[metric], s,e,channel,db) for s,e in
                [(previous_start,previous_end),(current_start,current_end)]]
    result = {"metric":metric,"channel":channel,"steps":["validate_windows","get_previous_metric","get_current_metric","verify_and_compare"],
              "evidence":evidence,"data_source":"synthetic demo","causal_claim":False}
    if any(item["status"] != "answered" or item.get("metric") != metric for item in evidence):
        return dict(result,status="abstained",reason="Both approved metrics must be available")
    old,new=(item["value"] for item in evidence)
    return dict(result,status="answered",previous=old,current=new,
                absolute_change=new-old,percent_change=100*(new-old)/old if old else None,
                unit=evidence[0]["unit"],note="Absolute change uses metric units (percentage points for rates); comparison is descriptive, not causal.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("metric",choices=QUESTIONS)
    p.add_argument("--previous",nargs=2,required=True)
    p.add_argument("--current",nargs=2,required=True)
    p.add_argument("--channel",default="All")
    args=p.parse_args()
    print(json.dumps(compare(args.metric,*args.previous,*args.current,args.channel),indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
