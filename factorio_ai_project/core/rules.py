
from .metrics import classify, suggestion

def summarize(rows):
    out=[]
    for r in rows:
        status = classify(r["util"], r["avg_wait"])
        hint = suggestion(r["node"], r["util"], r["avg_wait"])
        r2 = dict(r); r2["status"]=status; r2["suggestion"]=hint
        out.append(r2)
    return out
