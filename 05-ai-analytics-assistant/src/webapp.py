"""Local browser demo on localhost only; no external APIs or raw user-level data."""
import argparse,json
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs
from src.assistant import answer
from src.data import CHANNELS,DB,ROOT

def render(question="",start="2026-08-01",end="2026-09-30",channel="All",result=None):
    options="".join(f'<option{" selected" if c==channel else ""}>{escape(c)}</option>' for c in ("All",*CHANNELS))
    output=""
    if result:
        if result["status"]=="answered":
            val=result["value"];unit=result["unit"]
            display=f"{val:,.0f}" if unit=="users" else f"{val:,.2f}"
            output=f'<section><div class="muted">RESULT · {escape(result["title"])}</div><div class="number">{escape(display)} {escape(unit)}</div><p>{escape(result["definition"])}</p><p class="muted">Cohort dates: {escape(result["requested_start"])} to {escape(result["effective_end"])} · {escape(result["channel"])} · {result["matched_daily_channel_rows"]} daily-channel rows</p></section>'
        else:
            output=f'<section><h2>Cannot answer safely</h2><p>{escape(result.get("reason","Undefined result"))}</p></section>'
        output+=f'<details><summary>SQL evidence and routing details</summary><pre>{escape(json.dumps(result,ensure_ascii=False,indent=2))}</pre></details>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Analytics Assistant</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f3f6f8;color:#203549;font:16px system-ui,sans-serif}}main{{max-width:890px;margin:48px auto;padding:0 20px}}header{{border-bottom:1px solid #cedbe0;margin-bottom:24px;padding-bottom:18px}}h1{{margin:0;font-size:clamp(24px,4vw,36px)}}h2{{font-size:19px}}.muted{{color:#50697a;font-size:14px}}form,section,details{{background:white;border:1px solid #dbe4e8;border-radius:12px;padding:22px;margin:16px 0}}label{{display:block;font-weight:600;margin-bottom:6px}}input,select{{width:100%;border:1px solid #a9b8c3;border-radius:6px;padding:12px;font:inherit}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;margin:16px 0}}button{{background:#087b77;color:white;font:bold 16px system-ui;border:0;padding:12px 24px;border-radius:7px;cursor:pointer}}.number{{font-size:44px;font-weight:700;color:#087b77}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}}summary{{cursor:pointer;font-weight:600}}.examples{{font-size:14px;line-height:1.7}}
    </style></head><body><main><header><h1>AI Analytics Assistant</h1><p class="muted">Synthetic mobile-app cohorts · verified KPI SQL · local demo</p></header>
    <form method="post"><label for="q">Ask one KPI question</label><input id="q" name="question" required maxlength="240" value="{escape(question,quote=True)}" placeholder="What is D7 retention?">
    <div class="grid"><div><label for="start">Acquisition start</label><input id="start" type="date" name="start" min="2026-08-01" max="2026-09-30" value="{escape(start,quote=True)}"></div><div><label for="end">Acquisition end</label><input id="end" type="date" name="end" min="2026-08-01" max="2026-09-30" value="{escape(end,quote=True)}"></div><div><label for="channel">Channel</label><select id="channel" name="channel">{options}</select></div></div>
    <button type="submit">Ask assistant</button><p class="examples">Supported KPIs: acquired users · activation rate · D7 retention · net revenue · cost per acquired user · ROAS. Set dates and channel using the controls, not the question.</p></form>{output}<p class="muted">Offline NLP classification and approved query templates, not unrestricted Text-to-SQL or a deployed LLM. No real business data.</p></main></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send_page(self,page,status=200):
        data=page.encode("utf-8");self.send_response(status);self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff");self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'");self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path!="/":self.send_error(404);return
        self.send_page(render())
    def do_POST(self):
        if self.path!="/":self.send_error(404);return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=4096:raise ValueError()
            fields=parse_qs(self.rfile.read(n).decode("utf-8"),max_num_fields=8)
            q=fields.get("question",[""])[0];s=fields.get("start",[""])[0];e=fields.get("end",[""])[0];c=fields.get("channel",[""])[0]
            result=answer(q,s,e,c,DB,ROOT/"reports/audit.jsonl")
            self.send_page(render(q,s,e,c,result))
        except (ValueError,UnicodeError):self.send_error(400)

def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8765);args=p.parse_args()
    if not DB.exists():raise SystemExit("Run python -m src.data first")
    print(f"Local demo: http://127.0.0.1:{args.port}")
    ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
if __name__=="__main__":main()
