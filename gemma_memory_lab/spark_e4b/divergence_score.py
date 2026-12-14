"""Offline intervention outcomes. A token preference is never counted as a graded answer."""
from pathlib import Path
import json
import numpy as np
from divergence_inputs import payload
from latent_score import checksum
from panels import HERE
from jobs import get
from transport_score import sources
from intent_score import collect,evaluate

SITES=("24","36")
KINDS=("matched","empty","rotated","scaled")


def read():
    root=Path("divergence")
    obj=get(root/"divergence.result")
    assert obj["complete"]
    m=obj["manifest"]
    prior=get("latent/manifest.json")
    assert all(m[k]==prior[k] for k in ("model","seed","tokenizer","template"))
    assert list(map(str,m["sites"]))==list(SITES) and m["conditions"]==list(KINDS)
    assert get(root/"natural.inputs")==payload()
    for p in ("natural.inputs","latent_base.py","latent_forward.py","divergence_forward.py","fork_tokens.py","jobs.py"):
        origin=root if p.endswith(".inputs") else Path("latent") if p=="latent_base.py" else HERE
        assert checksum(origin/p)==m["files"][p]
    rows={}
    for batch in obj["batches"]:
        n=len(batch["rows"])
        def unpack(o,j):
            if isinstance(o,dict):
                return {k:unpack(v,j) for k,v in o.items()}
            assert len(o)==2*n and np.isfinite(o).all()
            return o[2*j:2*j+2]
        for j,(i,prefix,stop) in enumerate(batch["rows"]):
            assert i not in rows and prefix>=0
            rows[i]=dict(unpack(batch["info"],j),prefix=prefix,stop=stop)
    assert sorted(list(rows)+obj["identical"])==list(range(160))
    return rows


def gather(xs):
    if isinstance(xs[0],dict):
        return {k:gather([x[k] for x in xs]) for k in xs[0]}
    return np.asarray(xs)


def details(rows,ix,t,grade):
    if not ix:
        return {"n":0}
    raw=gather([rows[i] for i in ix])
    orig=raw["base"]
    s=orig["margin"]
    assert s.shape==(len(ix),2)
    groups=[t[i]["group_id"] for i in ix]
    rec=grade["recall"]
    app=grade["apply"]
    assert all(rec[i] is not None and app[i] is not None for i in ix)
    donor_better=np.asarray([[rec[i]<app[i],app[i]<rec[i]] for i in ix])
    donor_worse=donor_better[:,::-1]
    out=dict(n=len(ix),directions=s.size,stop=int(raw["stop"].sum()),
        zero_prefix=int(sum(raw["prefix"]==0)),base_top=int(orig["original"].sum()),
        base_other_top=int(orig["other"].sum()),base_other_preferred=int((s>0).sum()),
        base_tie=int((s==0).sum()),matched_both_top=int(orig["original"].all(axis=1).sum()),
        donor_better=int(donor_better.sum()),apply_better=int(donor_better[:,0].sum()),layers={})
    for layer in SITES:
        data=raw[layer]
        ratios=data["empty_norm"][:,0]/data["norm"][:,0]
        layer_stats=dict(mean_cos=float(data["cosine"].mean()),mean_relative_norm=float(ratios.mean()),
                         median_relative_norm=float(np.median(ratios)),edits={},comparisons={})
        out["layers"][layer]=layer_stats
        for k in KINDS:
            arm=data[k]
            z=arm["margin"]
            diff=z-s
            switched=(z>0)&(s<0)
            hit=arm["other"]
            layer_stats["edits"][k]=dict(other_preferred=int(sum((z>0).flatten())),
                    both_directions=int((z>0).all(axis=1).sum()),
                    both_top=int(hit.all(axis=1).sum()),ties=int((z==0).sum()),
                    crossed=int(switched.sum()),opposite_crossed=int(((s>0)&(z<0)).sum()),
                    original_top=int(arm["original"].sum()),other_top=int(hit.sum()),
                    unobserved_top=int((~(arm["original"]|hit)).sum()),
                    better_donor_top=int((hit&donor_better).sum()),worse_donor_top=int((hit&donor_worse).sum()),
                    mean_signed_change=float(diff.mean()),median_signed_change=float(np.median(diff)),
                    toward_other=int((diff>0).sum()),away=int((diff<0).sum()))
        for a,b in (("matched","scaled"),("matched","empty"),("empty","rotated"),("scaled","rotated")):
            def difference(x,y):
                return sources((x.astype(float)-y).mean(1).tolist(),groups)
            u,v=data[a],data[b]
            layer_stats["comparisons"][a+"_vs_"+b]=dict(
                    preferred=difference(u["margin"]>0,v["margin"]>0),
                    other_top=difference(u["other"],v["other"]),
                    margin=difference(u["margin"],v["margin"]))
    return out


def summary():
    rows=read()
    data,answers=collect()
    t=get("intent_targets.json")
    primary,_=evaluate(data,t,answers,False)
    repeat,_=evaluate(data,t,answers,False,True)
    out={}
    for b in ("locomo","longmemeval"):
        idx=[i for i,v in enumerate(t) if v["benchmark"]==b]
        ix=[i for i in idx if i in rows]
        mixed=lambda s:[i for i in ix if s["recall"][i]!=s["apply"][i]]
        assert all(primary["recall"][i]==primary["apply"][i] for i in idx if i not in rows)
        out[b]=dict(n=len(idx),identical=len(idx)-len(ix),all=details(rows,ix,t,primary),
                    first=details(rows,[i for i in ix if rows[i]["prefix"]==0],t,primary),
                    later=details(rows,[i for i in ix if rows[i]["prefix"]>0],t,primary),
                    replayed_mixed=details(rows,[i for i in mixed(primary)
                                            if all(rows[i]["base"]["original"])],t,primary),
                    replayed=details(rows,[i for i in ix if all(rows[i]["base"]["original"])],t,primary),
                    mixed=details(rows,mixed(primary),t,primary),
                    majority_mixed=details(rows,mixed(repeat),t,repeat))
    return out


if __name__=="__main__":
    print(json.dumps(summary(),indent=2,allow_nan=False))
