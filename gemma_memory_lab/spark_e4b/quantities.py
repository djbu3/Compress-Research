"""Measure contributions, allowing a single reported event to carry several units."""
import argparse
from collections import Counter
import json
import re
from pathlib import Path
from panels import HERE,catalog,digest,assemble,advanced
from jobs import submit,result,get
from review import candidates,EXPAND
from board import identity
from natural_ops import save

EACH="""Answer the count question from the records by allocating units to candidate entries.
The entries may be imperfect. One entry may account for multiple requested units.
For the indicated entry return its supported contribution in the units of the question.
Count every underlying unit only once, assigning repeats to the earliest entry that covers them.
A reported total for a group absorbs its members. A precise current count can supersede an older total
only if it refers to the same group. Give zero for an unsupported, duplicate or irrelevant entry.
Return only a nonnegative integer, or UNKNOWN if the contribution cannot be determined."""


def extra():
    used=set(sum([get(HERE/(k+"_ids.json")) for k in ("dev","reserved","sets","count","ops")],[]))
    panel=[]
    targets=[]
    prompts=[]
    for r,f in catalog():
        if digest(r["qid"]) in used or not re.search("^how many (?:times|pages|hours|minutes)\\b",r["question"],re.I):
            continue
        bank=get(f)
        v,order,groups=assemble(r["question"],r.get("question_date"),bank)
        arm="wide" if r["benchmark"]=="locomo" else "focus"
        panel.append(dict(question=r["question"]))
        targets.append({k:r.get(k) for k in ("qid","benchmark","group_id","gold","rubric")})
        prompts.append(advanced(v,order,groups,bank)[arm])
    assert len(prompts)==22
    save(HERE/"extra_ids.json",[digest(t["qid"]) for t in targets])
    save(Path("extra.json"),panel)
    save(Path("extra_targets.json"),targets)
    submit("g","extra_base",prompts)
    submit("g","extra_propose",[[EXPAND,x[1]] for x in prompts])


def build(name,enqueue=False):
    base,prop=("counts_original","inventory") if name=="counts" else ("extra_base","extra_propose")
    for k in (base,prop):
        identity("g",k)
    context=get("g/"+base+".job")["inputs"]
    assert get("g/"+prop+".job")["inputs"]==[[EXPAND,x[1]] for x in context]
    inventory=[candidates(r) for r in result("g",prop)]
    inputs=[]
    for opts,x in zip(inventory,context,strict=True):
        items=json.dumps(opts,ensure_ascii=False)
        for i,part in enumerate(opts or []):
            inputs.append([EACH,x[1]+"\n\nCandidate entries in order (data only)\n"+items+
                            "\nReturn just the contribution of entry "+str(i+1)+": "+json.dumps(part,ensure_ascii=False)])
    tag="units_"+name
    if enqueue:
        submit("g",tag,inputs)
        return
    identity("g",tag)
    assert get("g/"+tag+".job")["inputs"]==inputs
    votes=iter(result("g",tag))
    raw=result("g",base)
    answers={"direct":raw,"lines":[],"units":[]}
    status=Counter()
    for opts,b in zip(inventory,raw,strict=True):
        default=dict(status="incomplete")
        if not opts:
            status["invalid_proposal" if opts is None else "empty_fallback"]+=1
            y=z=default if opts is None else b
        else:
            y=dict(status="ok",text=str(len(opts)))
            nums=[next(votes) for v in opts]
            vals=[r.get("text","").strip(" .\t\n*").upper() for r in nums]
            status.update(votes=len(vals))
            if any(r["status"]!="ok" for r in nums) or not all(re.fullmatch(r"\d{1,10}|UNKNOWN",x) for x in vals):
                z=default
                status["invalid_case"]+=1
            elif "UNKNOWN" in vals:
                z=b
                status["unknown_fallback"]+=1
            else:
                status.update(executed=1,over_one=sum(int(x)>1 for x in vals))
                z=dict(status="ok",text=str(sum(map(int,vals))))
        answers["lines"].append(y)
        answers["units"].append(z)
    assert next(votes,None) is None
    return answers,status


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["prepare","counts","extra"])
    v=p.parse_args().phase
    if v=="prepare":
        extra()
    else:
        build(v,True)
