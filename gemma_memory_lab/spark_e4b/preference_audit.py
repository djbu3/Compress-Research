"""OFFLINE evaluator sensitivity only. This module cannot submit anything to an answer role."""
from collections import Counter
import json
import argparse
from jobs import get,result,submit,sha
from board import identity
from evaluate import grade_inputs,decode
from panels import catalog
import transport_score
import intent_score


def run(panel,enqueue):
    ts=get(panel+"_targets.json")
    kinds={r["qid"]:r["question_type"] for r,f in catalog()}
    data,answers=(transport_score if panel=="transport" else intent_score).collect()
    ix=[i for i,t in enumerate(ts) if t["benchmark"]=="longmemeval"
        and kinds[t["qid"]]=="single-session-preference"
        and (panel=="intent" or data[i]["split"]=="test")]
    references=[ts[i]["gold"] for i in ix]
    assert len(set(references))==len(ix)>1 and all(isinstance(v,str) for v in references)
    messages={}
    keys={}
    for name,values in answers.items():
        for control in (False,True):
            refs=references[1:]+references[:1] if control else references
            prompts,positions=grade_inputs([data[i] for i in ix],
                 [{"rubric":[v]} for v in refs],[values[i] for i in ix])
            hashes=[sha(json.dumps(p)) for p in prompts]
            messages.update(zip(hashes,prompts,strict=True))
            keys[name,control]=[hashes[p[0]] if p else None for p in positions]
    ordered=sorted(messages)
    inputs=[messages[h] for h in ordered]
    role="preference_"+panel
    if enqueue:
        return submit("j",role,inputs)
    identity("j",role)
    assert get("j/"+role+".job")==dict(seed=17,inputs=inputs)
    rows=result("j",role)
    grades={h:decode(rows,[j],True) for j,h in enumerate(ordered)}
    out=dict(n=len(ix),distinct=len(ordered),arms={})
    rivals={}
    for name in answers:
        a,b=([grades.get(h) for h in keys[name,c]] for c in (False,True))
        rivals[name]=a
        out["arms"][name]=dict(n=len(a),full=a.count(1),partial=a.count(.5),none=a.count(0),
             failed=a.count(None),permuted_full=b.count(1),permuted_partial=b.count(.5),permuted_failed=b.count(None),
             positive_delta=sum((x or 0)>(y or 0) for x,y in zip(a,b,strict=True)),
             negative_delta=sum((x or 0)<(y or 0) for x,y in zip(a,b,strict=True)))
    if panel=="intent":
        out["matched"]={}
        for x,y in [("apply","recall"),("apply","empty_apply"),("empty_apply","empty_recall")]:
            paired=[(u,v) for u,v in zip(rivals[x],rivals[y],strict=True) if None not in (u,v)]
            out["matched"][x+" vs "+y]=dict(complete=len(paired),fixes=sum(u==1 and v<1 for u,v in paired),
                     losses=sum(u<1 and v==1 for u,v in paired))
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel",choices=["intent","transport"])
    p.add_argument("--enqueue",action="store_true")
    args=p.parse_args()
    run(args.panel,args.enqueue)
