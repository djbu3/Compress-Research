"""Score gated answers with exactly the same independent per-answer verdicts."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from board import MODELS, report
from evaluate import evaluate
from jobs import get, sha
from gemma_memory_lab.metrics import paired_comparison
from preference import natural


def selected(panel, expected):
    path=Path("tune")/(panel+".choices")
    doc=get(path)
    decision=get(path.with_suffix(".decision"))
    assert decision["parent"]==MODELS["g"] and decision["checkpoint"]==expected
    assert decision["input_sha"]==sha(path.read_text())
    tags=[doc["left"],doc["right"]]
    assert natural(*tags,doc["context"])==doc
    report("g",panel,tags)  # check hashes, judge, reader, IDs
    t=get(panel+"_targets.json")
    def flat(tag):
        source=evaluate("g",tag,panel,panel+"_targets")
        iters={suite:iter(rows) for suite,rows in source.items()}
        return [next(iters[x["benchmark"]]) for x in t]
    raw,alternative=map(flat,tags)
    chosen={}
    for key,margins in decision["margin"].items():
        assert all(math.isfinite(v) for v in margins)
        lookup=dict(zip(doc["indices"],margins,strict=True))
        rows=[]
        for i,(a,b) in enumerate(zip(raw,alternative,strict=True)):
            # Identical answers and exact ties route to the first answer.
            # Do not drop upstream failures.
            rows.append((None,"error") if a[1]!="ok" or b[1]!="ok"
                        else (b if lookup.get(i,0)<0 else a))
        chosen[key]=rows
    out=defaultdict(dict)
    for mode,answers in chosen.items():
        for benchmark in sorted({r["benchmark"] for r in t}):
            ids=[i for i,r in enumerate(t) if r["benchmark"]==benchmark]
            values={"correct":int(sum(answers[i][0] or 0 for i in ids)),"n":len(ids),
                    "failed":sum(answers[i][1]!="ok" for i in ids),
                    "different_text":sum(i in doc["indices"] for i in ids)}
            for ref,base in [("raw",raw),("linked",alternative),("base",chosen["base"])]:
                compare=paired_comparison([dict(qid=t[i]["qid"],group_id=t[i]["group_id"],
                    status=answers[i][1],score=answers[i][0],baseline_status=base[i][1],
                    baseline_score=base[i][0]) for i in ids])
                values["vs_"+ref]={k:compare[k] for k in ("paired_n","fixes","regressions","delta_pp","ci95_pp")}
            out[mode][benchmark]=values
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("panel")
    p.add_argument("expected_checkpoint")
    args=p.parse_args()
    print(json.dumps(selected(args.panel,args.expected_checkpoint),indent=2))
