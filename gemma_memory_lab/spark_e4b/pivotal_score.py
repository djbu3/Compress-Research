"""Score answer sufficiency separately from predicting any single completion."""
from collections import Counter,defaultdict
import json
import argparse
from jobs import get,result,sha
from pathlib import Path
from board import MODELS
from panels import HERE
from exchange import PEOPLE
from board import identity
from exchange_score import name
from mechanism_score import interval
from pivotal import plan,outcomes


def robust(a,b):
    # An abstention in a fully specified completion is not a valid name.
    if None in (a,b) or "UNKNOWN" in (a,b):
        return None
    return a if a==b else "UNKNOWN"


def finite(inputs):
    root=Path("names")
    d=get(root/"names.decision")
    meta=d["receipt"]
    assert meta["parent"]==MODELS["g"]
    assert meta["template_sha"]==get(HERE/"receipt.json")["hashes"]["chat_template.jinja"]
    assert meta["input_sha"]==sha((root/"names.inputs").read_text()) and get(root/"names.inputs")==inputs
    vocab=PEOPLE+["UNKNOWN"]
    assert meta["vocab_sha"]==sha((root/"vocab.json").read_text()) and get(root/"vocab.json")==vocab
    assert len(vocab)==len(set(meta["rows"]))==17
    assert all(-1<=i<len(vocab) for i in d["winners"])
    return [dict(status="ok",text=vocab[i]) if i>=0 else dict(status="tie") for i in d["winners"]],meta


def score(role):
    worlds,seq=plan(12 if role=="luna" else 48)
    inputs=[p for i,t,k,p in seq]
    extra={}
    if role=="finite":
        rows,extra["receipt"]=finite(inputs)
        identity("g","pivotal")
        assert get("g/pivotal.job")==dict(seed=17,inputs=inputs)
        original=result("g","pivotal")
        pairs=defaultdict(Counter)
        for (i,t,k,p),row,base in zip(seq,rows,original,strict=True):
            y=outcomes(worlds[i])[k][t]
            b=name(worlds[i],base)
            a=row.get("text")
            for group in ("all","valid" if b else "invalid","gap" if k.endswith("gap") else "specified"):
                pairs[group].update(n=1,base=int(b==y),constrained=int(a==y),
                    repairs=int(b!=y and a==y),losses=int(b==y and a!=y),
                    absent=int(a not in (*worlds[i].names,"UNKNOWN",None)))
        extra["vs_open"]=pairs
    elif role=="luna":
        from luna import suite
        from luna_score import answers
        assert inputs==suite("pivotal")
        rows=answers("pivotal")
    else:
        identity(role,"pivotal")
        assert get(role+"/pivotal.job")==dict(seed=17,inputs=inputs)
        rows=result(role,"pivotal")
    observed=defaultdict(dict)
    for (i,t,k,p),row in zip(seq,rows,strict=True):
        observed[i,t][k]=row.get("text") if role=="finite" else name(worlds[i],row)
    out={}
    for section,indices in [("all",range(len(worlds))),("matched",range(12))]:
        cells=defaultdict(Counter)
        effects=defaultdict(list)
        for i in indices:
            truth=outcomes(worlds[i])
            tx=truth["ordinary"]
            reports={}
            diffs={}
            for t,y in tx.items():
                p=observed[i,t]
                a,b=p["ordinary"],p["swapped"]
                cells[t+"/position"].update(n=1,ordinary=int(a==y),swapped=int(b==y),
                    ordinary_latest=int(a==tx["recent"]),swapped_previous=int(b==tx["previous"]),
                    literal_switch=int(a==tx["recent"] and b==tx["previous"]),
                    reverse_switch=int(a==tx["previous"] and b==tx["recent"]),
                    invalid=int(a is None)+int(b is None),repairs=int(b==y and a!=y),losses=int(a==y and b!=y))
                diffs[t]=int(b==y)-int(a==y)
                for gap in ("direct","remote"):
                    key=gap+"_gap"
                    omitted=gap+"_no"
                    answer=truth[key][t]
                    d=p[key]
                    alt=p[omitted]
                    separate=robust(a,alt)
                    reports[t,gap]=int(d=="UNKNOWN")
                    for bucket in [t+"/"+gap,"uncertain" if answer=="UNKNOWN" else "definite","all"]:
                        cells[bucket].update(n=1,needs_unknown=int(answer=="UNKNOWN"),response_unknown=int(d=="UNKNOWN"),
                            direct_correct=int(d==answer),direct_invalid=int(d is None),both_right=int(a==y and alt==truth[omitted][t]),
                            no_correct=int(alt==truth[omitted][t]),no_invalid=int(alt is None),
                            completion_correct=int(separate==answer),completion_invalid=int(separate is None),
                            completion_unknown=int(separate=="UNKNOWN"),
                            repairs=int(d!=answer and separate==answer),losses=int(d==answer and separate!=answer),
                            direct_error_both_right=int(a==y and alt==truth[omitted][t] and d!=answer))
            for t,v in diffs.items():
                effects["swap_"+t].append(v)
                effects["direct_gap_minus_remote_unknown_"+t].append(reports[t,"direct"]-reports[t,"remote"])
            effects["position_interaction"].append(diffs["previous"]-diffs["recent"])
            effects["unknown_interaction"].append(reports["previous","direct"]-reports["previous","remote"]
                        -reports["state","direct"]+reports["state","remote"])
        out[section]=dict(cells=cells,effects={k:interval(v) for k,v in effects.items()})
    return dict(status=Counter(r["status"] for r in rows),**extra,**out)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","luna","finite"])
    print(json.dumps(score(p.parse_args().role),indent=2))
