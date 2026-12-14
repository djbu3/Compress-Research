"""Natural, question-disjoint exploratory transfer. No benchmark labels in the harness."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import re
from jobs import get,submit,result,sha
from evaluate import grade_inputs,decode
from board import identity
from panels import HERE,catalog,digest,assemble,advanced
from gemma_memory_lab.metrics import paired_comparison

NUMBER="""Determine the count requested by the final question. Include only supported events or objects that meet every condition. Preserve actor, timing, actions and corrections. A proposal alone is not an action. Count distinct qualifying instances, avoiding duplicates. If only a reliable total is reported, use it. If the count cannot be determined return UNKNOWN. Otherwise return ONLY the integer."""
LIST="""Determine which events or objects meet the final question's conditions. Preserve actor, timing, actions and corrections. A proposal alone is not an action. Return ONLY a JSON array of strings, one identifying phrase per distinct qualifying instance. Merge repeat mentions. If there is only a reliable reported total with no itemization return ONLY that integer. If unknown return UNKNOWN. An empty array is for a known count of zero."""
ARMS=("original","number","list")
SELECT=re.compile(r"(?i)^how many (?!days?|weeks?|months?|years?|hours?|minutes?|times?|seconds?|miles?|pages?|followers?|kilometers?|dollars?)\b")


def build():
    used=set(sum([get(HERE/(k+"_ids.json")) for k in ("dev","reserved","sets")],[]))
    data=defaultdict(list)
    targets=[]
    panel=[]
    for r,f in catalog():
        if digest(r["qid"]) in used or not SELECT.match(r["question"]):
            continue
        bank=get(f)
        v,order,episodes=assemble(r["question"],r.get("question_date"),bank)
        # Fixed by dataset before this diagnostic. No per-item label routing.
        arm="wide" if r["benchmark"]=="locomo" else "focus"
        base=advanced(v,order,episodes,bank)[arm]
        data["original"].append(base)
        data["number"].append([NUMBER,base[1]])
        data["list"].append([LIST,base[1]])
        targets.append({k:r.get(k) for k in ("qid","benchmark","group_id","gold","rubric")})
        panel.append({"question":r["question"]})
    assert Counter(t["benchmark"] for t in targets)=={"locomo":19,"longmemeval":62}
    for stem,doc in ((Path("counts_targets.json"),targets),(Path("counts.json"),panel),
                     (HERE/"count_ids.json",[digest(t["qid"]) for t in targets])):
        if stem.exists():
            assert get(stem)==doc
        else:
            stem.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n")
    for role in ("g","r"):
        for arm,prompts in data.items():
            submit(role,"counts_"+arm,prompts)


def process(arm,row):
    if row["status"]!="ok":
        return "failed",{"status":"incomplete"}
    if arm=="original":
        return "free",row
    s=row["text"].strip()
    if arm=="list":
        s=re.sub(r"\A```(?:json)?\s*|\s*```\Z","",s,flags=re.I)
    if s.upper().strip(".* ")=="UNKNOWN":
        return "unknown",dict(status="ok",text="UNKNOWN")
    if re.fullmatch(r"\d{1,8}[.]?",s):
        return "numeric",dict(status="ok",text=str(int(s.strip("."))))
    if arm=="list":
        try:
            answers=json.loads(s)
        except ValueError:
            answers=None
        if isinstance(answers,list) and all(isinstance(x,str) and x.strip() for x in answers):
            normalized={" ".join(x.casefold().split()) for x in answers}
            return "members",dict(status="ok",text=str(len(normalized)))
    return "invalid",{"status":"incomplete"}


def graded(role,enqueue=False):
    ts=get("counts_targets.json")
    panel=get("counts.json")
    assert [digest(t["qid"]) for t in ts]==get(HERE/"count_ids.json")
    unique={}
    keys={}
    forms={}
    for arm in ARMS:
        tag="counts_"+arm
        identity(role,tag)
        assert all(p["question"] in x[1] for p,x in zip(panel,get(f"{role}/{tag}.job")["inputs"],strict=True))
        predictions=[process(arm,r) for r in result(role,tag)]
        forms[arm]=[k for k,r in predictions]
        prompts,idx=grade_inputs(panel,ts,[r for _,r in predictions])
        hashes=[sha(json.dumps(x)) for x in prompts]
        unique.update(zip(hashes,prompts,strict=True))
        keys[arm]=[hashes[i[0]] if i else None for i in idx]
    ids=sorted(unique)
    messages=[unique[k] for k in ids]
    judge="counts_"+role
    if enqueue:
        submit("j",judge,messages)
        return
    identity("j",judge)
    assert get(f"j/{judge}.job")=={"seed":17,"inputs":messages}
    grades=result("j",judge)
    scores={k:decode(grades,[i],False) for i,k in enumerate(ids)}
    return ts,keys,forms,scores


def evaluate(role,enqueue):
    data=graded(role,enqueue)
    if enqueue:
        return
    ts,keys,forms,scores=data
    report={}
    for suite in ("locomo","longmemeval"):
        ix=[i for i,t in enumerate(ts) if t["benchmark"]==suite]
        report[suite]={}
        for arm in ARMS:
            rows=[]
            for i in ix:
                x=scores.get(keys[arm][i])
                b=scores.get(keys["original"][i])
                rows.append(dict(qid=ts[i]["qid"],group_id=ts[i]["group_id"],score=x,
                                 status="ok" if x is not None else "error",baseline_score=b,
                                 baseline_status="ok" if b is not None else "error"))
            comp=paired_comparison(rows)
            summary={k:comp[k] for k in ("paired_n","fixes","regressions","ci95_pp","complete")}
            summary.update(n=len(ix),correct=int(sum(r["score"] or 0 for r in rows)),
                           failed=sum(r["score"] is None for r in rows),
                           forms=Counter(forms[arm][i] for i in ix))
            report[suite][arm]=summary
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--score",choices=["g","r"])
    p.add_argument("--enqueue",action="store_true")
    args=p.parse_args()
    if args.score:
        evaluate(args.score,args.enqueue)
    else:
        build()
