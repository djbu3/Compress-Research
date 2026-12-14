"""Structured balance reader. No evaluation labels or reference imports."""
import re


def extract(source):
    start=int(re.search(r"of (\d+) (?:hours|credits)",source)[1])
    events={}
    for text in source.splitlines()[1:]:
        ref=re.match(r"^([A-Z])[. ]",text)[1]
        qty=int(re.search(r"\b(\d+) (?:hours|credits)",text)[1])
        if ref in events:
            raise ValueError("duplicate event code")
        events[ref]=qty
    if len(events)!=2:
        raise ValueError("expected two recorded events")
    return start,events


def answer(row):
    if row["status"]!="ok":
        return ""
    return row["text"].strip(" .\t*\n!").upper()


def integer(row):
    s=answer(row)
    return int(s) if re.fullmatch(r"\d{1,6}",s) else None


def execute(source,responses):
    start,events=extract(source)
    result={k:integer(responses[k]) for k in ("balance","arithmetic","scope","sum")}
    quantity=result["sum"]
    result["subtotal"]=None if quantity is None else start-quantity
    picked=answer(responses["ids"])
    labels=[] if picked=="NONE" else re.split(r"[\s,]+",picked)
    ok=bool(picked) and set(labels)<=set(events) and len(set(labels))==len(labels)
    result["ids"]=start-sum(events[k] for k in labels) if ok else None
    votes=[answer(responses[k]) for k in ("first","second")]
    result["binary"]=None
    if all(v in ("YES","NO") for v in votes):
        result["binary"]=start-sum(n for n,v in zip(events.values(),votes,strict=True) if v=="YES")
    return result
