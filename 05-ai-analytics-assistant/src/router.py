"""Offline bilingual NLP intent classifier with abstention; not an LLM."""
import re
import unicodedata
from functools import lru_cache
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

TRAIN={
 "acquired_users":["acquired users","how many new users","number of signups","count registrations","new registrations","user acquisition count","số người dùng mới","bao nhiêu lượt đăng ký","lượng user mới","khách mới bao nhiêu"],
 "activation_rate":["activation rate","day zero activation","share of users who activate","percent activated on first day","onboarding activation percentage","new user activation ratio","tỷ lệ kích hoạt","bao nhiêu phần trăm kích hoạt","tỷ lệ onboarding thành công","phần trăm người dùng kích hoạt"],
 "retention_d7":["day seven retention","d7 retention","how many users return on day 7 as a rate","return rate after one week","weekly return percentage","share returning a week later","tỷ lệ giữ chân ngày 7","retention d7","tỷ lệ quay lại sau một tuần","giữ chân sau 7 ngày"],
 "net_revenue_7d":["seven day net revenue","cohort revenue","net sales within first week","revenue from new-user cohorts","how much net revenue","week one revenue","doanh thu thuần 7 ngày","doanh thu từ cohort","tổng doanh thu thuần","doanh thu tuần đầu"],
 "cost_per_acquired":["cost per acquired user","cost per signup","acquisition cost per new user","paid cost per registration","cost to get one new user","cpa for new users","chi phí trên mỗi người dùng mới","chi phí mỗi lượt đăng ký","chi phí thu hút một user","giá mỗi khách mới"],
 "roas_7d":["cohort roas","return on ad spend","seven day roas","net revenue per advertising dollar","ad spend return ratio","revenue divided by paid spend","roas 7 ngày","hiệu quả trên chi phí quảng cáo","tỷ lệ doanh thu trên chi quảng cáo","mỗi đồng quảng cáo thu về bao nhiêu"],
 "unsupported":["predict next month revenue","show me individual users","calculate profit margin","tell me about weather","write an email","which customer churns","forecast lifetime value","show names and phone numbers","hello","calculate click through rate","dự báo doanh thu tháng sau","lợi nhuận ròng","danh sách cá nhân","thời tiết hôm nay","hello world"],
}
PATTERNS={
 "acquired_users":r"\b(?:acquired users|new users|signups|new registrations|new user count|nguoi dung moi|luot dang ky)\b",
 "activation_rate":r"\b(?:activation|activated|kich hoat|onboarding)\b",
 "retention_d7":r"\b(?:retention|d7|giu chan|quay lai|return rate)\b",
 "net_revenue_7d":r"\b(?:net revenue|net sales|doanh thu thuan|doanh thu tu cohort)\b",
 "cost_per_acquired":r"\b(?:cost per|cpa|chi phi moi|chi phi tren moi|chi phi thu hut)\b",
 "roas_7d":r"\b(?:roas|return on ad spend|per advertising dollar|hieu qua tren chi phi quang cao)\b",
}

def normalize(q):
    q=unicodedata.normalize("NFKD",q.lower().replace("đ","d"))
    return "".join(c for c in q if not unicodedata.combining(c))

@lru_cache(maxsize=1)
def model():
    texts,labels=[],[]
    for label,examples in TRAIN.items():
        texts.extend(normalize(x) for x in examples);labels.extend([label]*len(examples))
    return make_pipeline(TfidfVectorizer(analyzer="char_wb",ngram_range=(2,4)),
                         LogisticRegression(C=14,max_iter=1000,random_state=42)).fit(texts,labels)

def route(question):
    q=normalize(question.strip())
    if not q or len(q)>240: return None,"Invalid question length",0
    # Conservatively decline arbitrary SQL, overrides, PII, forecasting, unsupported breakdown and inline filters.
    if re.search(r"\b(?:select|insert|update|delete|drop|alter|attach|pragma|union|ignore|override|password|token|email|phone|forecast|install|installs|january|february|march|april|may|june|july|august|september|october|november|december|today|yesterday|month|device|country|campaign|predict|profit|margin|churn|click|cac|ltv|by channel|per channel|by day|du bao|loi nhuan|mat khau|google|meta|tiktok|organic|snapchat|facebook|thang|hom nay)\b|;|--|/\*|\b\d{4}-\d",q):
        return None,"Unsupported, unsafe or inline filter; use date/channel controls",0
    # Dates and channel filters are structured controls, not free-text interpretation.
    if re.search(r"\b(?:for|from|during|in|between|tai|trong)\b",q):
        return None,"Use structured date/channel controls; ask only for the KPI",0
    matching=[k for k,p in PATTERNS.items() if re.search(p,q)]
    if len(matching)>1:
        # Denominator words in an explicit cost or ROAS phrase do not create another intent.
        if "cost_per_acquired" in matching and set(matching)<= {"cost_per_acquired","acquired_users"}:
            matching=["cost_per_acquired"]
        elif "roas_7d" in matching and set(matching)<= {"roas_7d","net_revenue_7d"}:
            matching=["roas_7d"]
        else: return None,"Ask about one KPI at a time",0
    if matching: return matching[0],"catalog keyword",1.0
    m=model();p=m.predict_proba([q])[0];order=p.argsort()
    confidence=float(p[order[-1]]);label=m.classes_[order[-1]]
    if label=="unsupported" or confidence<.72 or confidence-p[order[-2]]<.20:
        return None,"Unsupported or ambiguous question; choose a listed KPI",confidence
    return str(label),"offline NLP classifier",confidence
