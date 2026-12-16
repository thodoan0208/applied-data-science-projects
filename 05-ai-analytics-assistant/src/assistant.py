"""Read-only KPI answer service. No user-generated SQL is executed."""
import argparse, hashlib, json, sqlite3
from contextlib import closing
from pathlib import Path
from src.data import ROOT, DB
from src.catalog import plan
from src.router import route

def open_readonly(db=DB):
    con=sqlite3.connect(Path(db).resolve().as_uri()+"?mode=ro",uri=True)
    con.execute("PRAGMA query_only=ON")
    def authorize(action,arg1,arg2,db_name,trigger):
        if action==sqlite3.SQLITE_SELECT: return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_READ and arg1=="cohort_daily": return sqlite3.SQLITE_OK
        if action==sqlite3.SQLITE_FUNCTION and (arg2 or "").lower() in {"count","sum","coalesce"}:
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    con.set_authorizer(authorize)
    return con

def answer(question,start="2026-08-01",end="2026-09-30",channel="All",db=DB,audit=None):
    intent,reason,confidence=route(question)
    result={"status":"abstained","reason":reason,"confidence":round(confidence,4)}
    if intent:
        try:
            m,sql,params,effective_end=plan(intent,start,end,channel)
            with closing(open_readonly(db)) as con:
                matched,numerator,denominator=con.execute(sql,params).fetchone()
            if matched==0 or (denominator is not None and denominator==0):
                val=None
            elif denominator is None:
                val=numerator*m.multiplier
            else:
                val=numerator*m.multiplier/denominator*(100 if m.unit=="%" else 1)
            result={"status":"answered" if val is not None else "undefined","metric":intent,"title":m.title,
                    "definition":m.definition,"value":val,"unit":m.unit,"numerator_raw":numerator,
                    "denominator_raw":denominator,"matched_daily_channel_rows":matched,
                    "requested_start":start,"requested_end":end,"effective_end":effective_end,"channel":channel,
                    "maturity_filter_applied":m.mature,"paid_only":m.paid,"sql":sql,"parameters":params,
                    "router":reason,"confidence":round(confidence,4),"data_source":"synthetic demo"}
            if val is None:result["reason"]="No matching eligible cohorts or zero denominator"
        except ValueError as e:
            result={"status":"abstained","reason":str(e)}
    if audit:
        # Store a digest and status, never raw prompt, customer records or credentials.
        path=Path(audit);path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("a",encoding="utf-8") as f:
            f.write(json.dumps({"prompt_digest":hashlib.sha256(question.encode()).hexdigest(),
                                "status":result["status"],"metric":result.get("metric")})+"\n")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("question");p.add_argument("--start",default="2026-08-01")
    p.add_argument("--end",default="2026-09-30");p.add_argument("--channel",default="All")
    p.add_argument("--db",type=Path,default=DB)
    args=p.parse_args()
    print(json.dumps(answer(args.question,args.start,args.end,args.channel,args.db,ROOT/"reports/audit.jsonl"),indent=2,ensure_ascii=False))

if __name__=="__main__":main()
