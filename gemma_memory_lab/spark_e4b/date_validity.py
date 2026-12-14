"""EVALUATION ONLY. A calendar validity check on previously evaluated LoCoMo questions."""
from datetime import date,timedelta
import calendar
from collections import Counter,defaultdict
import argparse
import random
import json
import re
from transport_score import collect,evaluate
from evaluate import grade_inputs,evaluate as primary,decode
from jobs import get,result,submit
from board import identity

DAY=re.compile(r"\b("+"|".join(calendar.day_name)+r")\b",re.I)
STRUCT=re.compile(r"The (\w+) before (\d{1,2})\s*([A-Za-z]+),?\s+(\d{4})\.?",re.I)


def resolve(text):
    m=STRUCT.fullmatch(text.strip())
    if not m:
        raise ValueError("Unknown syntax")
    anchor=date(int(m[4]),list(calendar.month_name).index(m[3].title()),int(m[2]))
    day=list(calendar.day_name).index(m[1].title())
    delta=(anchor.weekday()-day)%7
    if not delta:
        raise ValueError("Same-day ambiguity")
    d=anchor-timedelta(days=delta)
    assert d==next(anchor-timedelta(days=k) for k in range(1,7)
                   if (anchor-timedelta(days=k)).strftime("%A").lower()==m[1].lower())
    return d,anchor


def cases():
    data,r=collect()
    labels=get("transport_targets.json")
    grades,_=evaluate(data,r,labels,False)
    for panel in ("dev","reserved","transport"):
        ts=get(panel+"_targets.json")
        source=get(panel+".json")
        loc=0
        for i,t in enumerate(ts):
            if t["benchmark"]!="locomo":
                continue
            ref=t["gold"]
            loc+=1
            if not DAY.search(str(ref)):
                continue
            truth,report=resolve(ref)
            if panel=="transport":
                answer=r["chrono"][i]
                original=grades["chrono"][i]
            else:
                assert panel=="reserved"
                answer=result("g","reserved_wide_0")[i]
                original=primary("g","reserved_wide_0","reserved","reserved_targets")["locomo"][loc-1][0]
            assert answer["status"]=="ok"
            observed=re.findall(r"\b\d{4}-\d{2}-\d{2}\b",answer["text"])
            assert len(observed)==1
            yield source[i],t,observed[0]==truth.isoformat(),original,dict(
               verbatim=ref,iso=truth.isoformat(),written=truth.strftime("%d %B %Y"),
               weekday=truth.strftime("%A %d %B %Y"),reference_anchor=report.isoformat(),
               preceding=(truth-timedelta(days=1)).isoformat(),following=(truth+timedelta(days=1)).isoformat())


def run(enqueue):
    seq=[]
    stats=Counter()
    for row,t,eq,grade,options in cases():
        stats.update(n=1,calendar_exact=int(eq),graded_correct=int(grade or 0),
            equivalent_rejected=int(eq and grade==0),mismatch_rejected=int(not eq and grade==0))
        for k,s in options.items():
            req,_=grade_inputs([row],[t],[dict(status="ok",text=s)])
            seq.append((k,req[0]))
    random.Random(147803).shuffle(seq)
    inputs=[x for k,x in seq]
    if enqueue:
        return submit("j","date_validity",inputs)
    identity("j","date_validity")
    assert get("j/date_validity.job")==dict(seed=17,inputs=inputs)
    votes=result("j","date_validity")
    cells=defaultdict(Counter)
    for i,(k,x) in enumerate(seq):
        s=decode(votes,[i],False)
        cells[k].update(n=1,accepted=int(s or 0),invalid=int(s is None))
    print(json.dumps(dict(actual=stats,judge_controls=cells),indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--enqueue",action="store_true")
    run(p.parse_args().enqueue)
