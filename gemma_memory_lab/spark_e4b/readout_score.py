"""Evaluate ranking within question separately from forecasting errors across questions."""
from collections import Counter
from pathlib import Path
import json
import argparse
from statistics import mean
from jobs import get,sha
from board import MODELS
from readout import labels,generate
from transport import ARMS
from transport_score import collect,evaluate,words,sources
from operation_score import discrimination
from followup_score import comparison


def win(scores,truth):
    wins=[int(a>b)+.5*int(a==b) for a,y in zip(scores,truth,strict=True)
          for b,z in zip(scores,truth,strict=True) if y>z]
    return mean(wins) if wins else None


def choose(scores):
    return max(range(len(scores)),key=lambda j:scores[j])


def load_scores(rows,answers,grades):
    root=Path("readout")
    meta=get(root/"readout_receipt.json")
    decisions=get(root/"test.decision")
    assert meta["parent"]==MODELS["g"] and meta["rows"]==[26915,7018]
    assert decisions["receipt_sha"]==sha((root/"readout_receipt.json").read_text())
    for k,h in meta["inputs"].items():
        assert h==sha((root/k).read_text())
    for k,v in generate(rows,answers).items():
        assert get(root/(k+".inputs"))==v
    assert get(root/"fit.labels")==labels(rows,grades)
    ix=[i for i,r in enumerate(rows) if r["split"]=="test"]
    assert len(ix)==160
    policy={}
    for key,v in decisions["gaps"].items():
        assert all(len(x)==5 for x in v)
        policy[key]={i:x[1:] if key!="question" else [x[0]]*4 for i,x in zip(ix,v,strict=True)}
    policy["short"]={i:[-len(words(answers[k][i])) if answers[k][i]["status"]=="ok" else -1e6
                  for k in ARMS] for i in ix}
    return meta,policy,ix


def main(repeat=False):
    rows,answers=collect()
    targets=get("transport_targets.json")
    grades,meta_grades=evaluate(rows,answers,targets,False,repeat)
    meta,policy,test=load_scores(rows,answers,grades)
    result={"receipt":meta,**meta_grades}
    for b in ("locomo","longmemeval"):
        ids=[i for i in test if targets[i]["benchmark"]==b]
        truth={i:[int(grades[k][i] or 0) for k in ARMS] for i in ids}
        mixed=[i for i in ids if min(truth[i])<max(truth[i])]
        groups=[targets[i]["group_id"] for i in mixed]
        summary=dict(n=len(ids),mixed=len(mixed),all_correct=sum(min(x) for x in truth.values()),
                     oracle=sum(max(x) for x in truth.values()),methods={})
        npos=sum(sum(x) for x in truth.values())
        summary.update(pairs_all=npos*(4*len(ids)-npos),
                       pairs_same_question=sum(sum(v)*(4-sum(v)) for v in truth.values()),
                       failed_slots=sum(grades[k][i] is None for k in ARMS for i in ids))
        paired={k:[win(s[i],truth[i]) for i in mixed] for k,s in policy.items()}
        for name,s in policy.items():
            chosen={i:ARMS[choose(s[i])] for i in ids}
            outputs=[grades[chosen[i]][i] if i in chosen else None for i in range(len(rows))]
            metric=comparison(targets,ids,outputs,grades["chrono"])
            metric.update(selected=Counter(chosen.values()),auc_chrono=discrimination(
                    [(1-truth[i][0],-s[i][0]) for i in ids]),
                    auc_pooled=discrimination([(1-y,-z) for i in ids for y,z in zip(truth[i],s[i],strict=True)]),
                    within=mean(paired[name]) if mixed else None)
            if mixed:
                for ctrl in ["question","ce","short","base"]:
                    metric["within_vs_"+ctrl]=sources([a-b for a,b in zip(paired[name],paired[ctrl],strict=True)],groups)
            summary["methods"][name]=metric
        result[b]=summary
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--repeat",action="store_true")
    main(parser.parse_args().repeat)
