"""Supplemental judge inputs use the same control verdicts as natural_counts."""
from collections import Counter
import argparse
import json
from review import predictions
from natural_counts import graded,process
from evaluate import grade_inputs,decode
from gemma_memory_lab.metrics import paired_comparison
from jobs import get,result,sha,submit
from board import identity


def score(enqueue):
    ts=get("counts_targets.json")
    panel=get("counts.json")
    proposals,stats=predictions()
    prompts=get("j/counts_g.job")["inputs"]
    known={sha(json.dumps(x)) for x in prompts}
    new={}
    arms={}
    for k,values in proposals.items():
        reqs,idx=grade_inputs(panel,ts,values)
        hashes=[sha(json.dumps(r)) for r in reqs]
        for h,r in zip(hashes,reqs,strict=True):
            if h not in known:
                new[h]=r
        arms[k]=[hashes[x[0]] if x else None for x in idx]
    novel=sorted(new)
    messages=[new[h] for h in novel]
    if enqueue:
        submit("j","review",messages)
        return
    _,keys,_,scores=graded("g")
    identity("j","review")
    assert get("j/review.job")=={"seed":17,"inputs":messages}
    grades=result("j","review")
    scores.update({h:decode(grades,[i],False) for i,h in enumerate(novel)})
    arms["original"]=keys["original"]
    out=dict(stats=stats,new_verdicts=len(novel))
    for suite in ("locomo","longmemeval"):
        out[suite]={}
        for a,b in [("original","original"),("total","original"),("reviewed","original"),("reviewed","total")]:
            pairs=[]
            for i,t in enumerate(ts):
                if t["benchmark"]!=suite:
                    continue
                y=scores.get(arms[a][i])
                x=scores.get(arms[b][i])
                pairs.append(dict(qid=t["qid"],group_id=t["group_id"],score=y,baseline_score=x,
                             status="ok" if y is not None else "error",baseline_status="ok" if x is not None else "error"))
            pairs_stat=paired_comparison(pairs)
            info={k:pairs_stat[k] for k in ("paired_n","fixes","regressions","ci95_pp","complete")}
            info.update(n=len(pairs),correct=sum(int(r["score"] or 0) for r in pairs),
                    failed=sum(r["score"] is None for r in pairs))
            out[suite][a+" vs "+b]=info
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--enqueue",action="store_true")
    score(p.parse_args().enqueue)
