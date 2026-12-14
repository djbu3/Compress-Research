"""Transfer from observed recommendation failures to new question IDs. No task labels."""
import random
import re
from pathlib import Path
from jobs import submit,get
from natural_ops import save
from panels import HERE,assemble,catalog,digest,advanced,question,READ

SEED=1041807
CUE=re.compile(r"\b(might|suggest\w*|recommend\w*|ideas|advice|should|would|tips|likely|could|think)\b|^i\b",re.I)
METHODS=("recall","apply","empty_recall","empty_apply")
USE=READ.replace("Give just the specific requested answer including units. If the answer cannot be established, say what is missing.",
"""For a factual question give the supported answer with units, or say which fact is missing.
For advice or a request to infer something, the proposed answer need not have been stated in the past. Treat stated preferences, circumstances and experiences as constraints. Use relevant ones to give a concrete suggestion or a plausible inference, with a short reason. Address the request itself. Make uncertainty clear. Never invent personal history or turn an inference into a reported fact.""")
assert USE!=READ


def choose():
    used=set(sum([get(HERE/(k+"_ids.json")) for k in ("dev","reserved","sets","count","ops","extra","transport")],[]))
    pool=sorted(((r,p) for r,p in catalog() if digest(r["qid"]) not in used),
                key=lambda x:digest(str(SEED)+x[0]["qid"]))
    out=[]
    for name in ("locomo","longmemeval"):
        reasons=[v for v in pool if v[0]["benchmark"]==name and CUE.search(v[0]["question"])][:40]
        controls=[v for v in pool if v[0]["benchmark"]==name and not CUE.search(v[0]["question"])]
        for r,path in reasons:
            # One-to-one pairing within the same source group. Match question length without replacement.
            available=[i for i,(c,p) in enumerate(controls) if c["group_id"]==r["group_id"]]
            j=min(available,key=lambda i:abs(len(controls[i][0]["question"].split())-len(r["question"].split())))
            out.extend([(r,path),controls.pop(j)])
    assert len(out)==160 and len({r["qid"] for r,f in out})==160
    return out


def forms(v,text):
    assert text.endswith(question(v))
    stripped="No conversation records supplied.\n\n"+question(v)
    return {"recall":[READ,text],"apply":[USE,text],
        "empty_recall":[READ,stripped],"empty_apply":[USE,stripped]}


def create():
    items=choose()
    save(HERE/"intent_ids.json",[digest(r["qid"]) for r,f in items])
    data=[]
    targets=[]
    req=[]
    for i,(r,f) in enumerate(items):
        bank=get(f)
        view,rank,order=assemble(r["question"],r.get("question_date"),bank)
        method="wide" if r["benchmark"]=="locomo" else "focus"
        p=advanced(view,rank,order,bank)[method]
        prompts=forms(view,p[1])
        assert prompts["recall"]==p
        data.append(dict(question=view["question"],date=view["date"]))
        targets.append({k:r.get(k) for k in ("qid","group_id","benchmark","gold","rubric")})
        req.extend((i,k,v) for k,v in prompts.items())
    random.Random(SEED).shuffle(req)
    save(Path("intent.json"),data)
    save(Path("intent_targets.json"),targets)
    save(Path("intent_order.json"),[[i,k] for i,k,p in req])
    submit("g","intent",[p for i,k,p in req])


if __name__=="__main__":
    create()
