"""Blind natural comparisons with a single verdict per exact judge prompt."""
import argparse
from pathlib import Path
import json
from board import identity
from natural_counts import graded
from natural_ops import predict,DAY
from review import generate
from jobs import get,submit,result,sha
from evaluate import grade_inputs,decode
from panels import HERE,digest
from gemma_memory_lab.metrics import paired_comparison


def heads():
    root=Path("pair")
    raw=root/"natural.inputs"
    r=get(root/"natural.decision")
    assert r["input_sha"]==sha(raw.read_text())
    assert r["receipt_sha"]==sha((root/"pair_receipt.json").read_text())
    groups,inputs=generate()
    assert inputs==get(raw)==get("g/review.job")["inputs"]
    original=result("g","counts_original")
    predictions={"direct":original}
    stats={}
    for mode,signs in r["signs"].items():
        assert len(inputs)==len(signs)
        votes=iter(signs)
        out=[]
        for candidates,base in zip(groups,original,strict=True):
            if candidates is None:
                out.append({"status":"incomplete"})
            elif not candidates:
                out.append(base)
            else:
                choices=[next(votes) for _ in candidates]
                out.append({"status":"incomplete"} if 0 in choices else
                           dict(status="ok",text=str(choices.count(1))))
        assert next(votes,None) is None
        predictions[mode]=out
        stats[mode]=dict(yes=signs.count(1),no=signs.count(-1),ties=signs.count(0),
             changed_from_base=sum(a!=b for a,b in zip(r["signs"]["base"],signs,strict=True)))
    return predictions,stats


def comparison(ts,ix,x,y):
    data=[dict(qid=ts[i]["qid"],group_id=ts[i]["group_id"],score=x[i],baseline_score=y[i],
         status="ok" if x[i] is not None else "error",baseline_status="ok" if y[i] is not None else "error") for i in ix]
    v=paired_comparison(data)
    out={k:v[k] for k in ("paired_n","source_groups","fixes","regressions","ci95_pp","complete")}
    out.update(n=len(ix),correct=sum(int(x[i] or 0) for i in ix),failed=sum(x[i] is None for i in ix))
    return out


def score(task,enqueue=False,*,archive_rows=False):
    temporal=task=="ops"
    panel=task if task in ("ops","extra") else "counts"
    data=get(panel+".json")
    targets=get(panel+"_targets.json")
    assert [digest(t["qid"]) for t in targets]==get(HERE/(("count" if panel=="counts" else panel)+"_ids.json"))
    assert all(t.get("gold") is not None and not t.get("rubric") for t in targets)
    if task in ("local","session"):
        from witnesses_count import compute,material
        from localize import natural
        import re
        terms,status,_=compute(True)
        identity("g","local_turn")
        assert get("g/local_turn.job")=={"seed":17,"inputs":natural()}
        votes=iter(result("g","local_turn"))
        observed=[]
        for text,records,q in material():
            raw=[next(votes) for _ in records]
            vals=[x.get("text","").strip(" .*\n").lower() for x in raw]
            good=all(r["status"]=="ok" for r in raw) and all(re.fullmatch(r"zero|\d{1,9}",v) for v in vals)
            observed.append(dict(status="ok",text=str(sum(0 if v=="zero" else int(v) for v in vals)))
                            if good else {"status":"incomplete"})
        assert next(votes,None) is None
        terms["isolated"]=observed
        if task=="session":
            from context_scope import evaluate
            extra,stats=evaluate()
            terms.update(extra)
            status.update(stats)
        base=result("g","counts_original")
        answers={"direct":base,**{k:base[:19]+x for k,x in terms.items()}}
    elif task in ("witness","spelled"):
        from witnesses_count import compute
        terms,status,_=compute(task=="spelled")
        base=result("g","counts_original")
        answers={"direct":base,**{k:base[:19]+x for k,x in terms.items()}}
    elif task in ("units","extra"):
        from quantities import build
        answers,status=build(panel)
    else:
        answers,status=predict() if temporal else heads()
    known={}
    if panel=="counts":
        known=graded("g")[3]
        identity("j","review")
        extra=get("j/review.job")["inputs"]
        evaluated=result("j","review")
        known.update({sha(json.dumps(q)):decode(evaluated,[i],False) for i,q in enumerate(extra)})
    reuse={"local":["spelled"], "session":["spelled","local"]}
    for prior in reuse.get(task,[]):
        tag="natural_"+prior
        prompts=get("j/"+tag+".job")["inputs"]
        verdict=result("j",tag)
        identity("j",tag)
        known.update({sha(json.dumps(req)):decode(verdict,[i],False) for i,req in enumerate(prompts)})
    keys={}
    unique={}
    for k,d in answers.items():
        requests,ix=grade_inputs(data,targets,d)
        hashes=[sha(json.dumps(q)) for q in requests]
        keys[k]=[hashes[x[0]] if x else None for x in ix]
        unique.update({h:q for h,q in zip(hashes,requests,strict=True) if h not in known})
    ordered=sorted(unique)
    messages=[unique[k] for k in ordered]
    tag="natural_"+task
    if enqueue:
        if messages:
            submit("j",tag,messages)
        else:
            print("All verdicts already on file")
        return
    if messages:
        identity("j",tag)
        assert get("j/"+tag+".job")==dict(seed=17,inputs=messages)
        grades=result("j",tag)
        known.update({k:decode(grades,[i],False) for i,k in enumerate(ordered)})
    scores={k:[known.get(h) for h in lst] for k,lst in keys.items()}
    if archive_rows:
        return panel,answers,keys,scores
    out=dict(status=status,novel_grades=len(ordered))
    cells={"locomo":[],"longmemeval":[]}
    for i,t in enumerate(targets):
        b=t["benchmark"]
        cells[b].append(i)
        if temporal:
            cells.setdefault(b+("/day" if DAY.search(data[i]["question"]) else "/state"),[]).append(i)
    for s,idx in cells.items():
        if task in ("witness","spelled","local","session") and s!="longmemeval":
            continue
        out[s]={}
        for k,x in scores.items():
            if s.endswith("/state") and k not in ("base","automatic"):
                continue
            controls=["base"] if temporal else (["direct","base"] if task=="heads" else ["direct","lines"])
            if task in ("witness","spelled"):
                controls=["direct","numbered","model"]
            if task=="local":
                controls=["direct","numbered","all"]
            if task=="session":
                controls=["direct","numbered","all","isolated","random"]
            for other in controls:
                out[s][k+" vs "+other]=comparison(targets,idx,x,scores[other])
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("task",choices=["heads","ops","units","extra","witness","spelled","local","session"])
    p.add_argument("--enqueue",action="store_true")
    args=p.parse_args()
    score(args.task,args.enqueue)
