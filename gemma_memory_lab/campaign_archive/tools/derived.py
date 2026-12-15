"""Extract numeric outputs and receipts, with no prompt text or natural state vectors."""
from pathlib import Path
import os
import json
import sys
import re
import importlib.metadata as dist
import platform
from snapshot import ARCH, STUDY, digest
from bundles import pack
from jobs import get, result, sha
from residuals import fit
from transport_score import collect, evaluate
from latent_natural import past_forecasts, calibrated
from latent_score import read, LAYERS, ridge
from context_score import checked
from external_score import forecasts
from external_inputs import collect as blind
import numpy as np


def data_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def validate(obj):
    if isinstance(obj,str):
        assert re.fullmatch("[A-Za-z0-9_@./-]+",obj) and len(obj)<=64
    elif isinstance(obj,dict):
        for k,v in obj.items():
            validate(k)
            validate(v)
    elif isinstance(obj,list):
        for x in obj:
            validate(x)


def main(root):
    os.chdir(root/"snapshot/lab"/STUDY)
    content = {}
    for name in """tune/dev.decision pair/natural.decision readout/fit.labels readout/intent.decision
        readout/test.decision failure_lookup.private transport_indices.json intent_order.json
        blind/order.json blind/sources.json external/external.json context/context.json
        divergence/divergence.result confirm_list.json""".split():
        value = get(name)
        validate(value)
        content[name] = Path(name)
    p = Path("../access-20261214/review_notes.json")
    assert set(get(p))<={"direct","precision","plan","set_detail","binding","speaker"}
    content["access/review_notes.json"] = p
    hist,rate = fit()
    content["reconstructed/residuals.json"] = data_bytes(dict(rate=rate,
        counts=[dict(features=list(k),counts=dict(v)) for k,v in sorted(hist.items())]))
    groups = sorted({x["group_id"] for p in Path().glob("*_targets.json") for x in get(p)}
                    |{x["group_id"] for x in get("blind/targets.json")})
    content["reconstructed/group_order.json"] = data_bytes([sha(k) for k in groups])
    rows,a = collect()
    t = get("transport_targets.json")
    fit_ids = [i for i,r in enumerate(rows) if r["split"]=="fit"]
    arrays=read(("chrono","recall","apply"))
    arrays.update(checked())
    site = LAYERS.index(30)
    table={}
    for vote in (False,True):
        y = evaluate(rows,a,t,False,vote)[0]["chrono"]
        origin = arrays["chrono"]
        for name,empty in (("chrono","absent"),("only","absent"),("recall","empty_recall"),("apply","empty_apply")):
            scores = calibrated(fit_ids,origin,arrays[name],y)
            if name=="chrono":
                scores.update(past_forecasts(rows,a,y,t))
            if not vote:
                scores["no_records"]=ridge(arrays["absent"]["state"][fit_ids,site],
                            np.array([y[i] for i in fit_ids]),arrays[empty]["state"][:,site])
            table[("vote/" if vote else "primary/")+name]={k:v.tolist() for k,v in scores.items()}
    for name, scores in forecasts(blind()[2]).items():
        table["external/"+name]={k:v.tolist() for k,v in scores.items()}
    content["reconstructed/forecasts.json"]=data_bytes(table)
    # Output confidence and prompt lengths, excluding embeddings and token sequences.
    for folder in ("latent","context","external"):
        for path in Path(folder).glob("*.npz"):
            if path.stem in ("operation","polarity","patch"):
                continue
            with np.load(path,allow_pickle=False) as d:
                content["reconstructed/"+str(path.with_suffix(".json"))]=data_bytes(
                    {k:d[k].tolist() for k in ("metrics","length") if k in d})
    pack("numeric",content)
    runtime, gpu, image = (root/"work/runtime.json").read_text().splitlines()
    env = dict(host=dict(python=platform.python_version(),arch=platform.machine(),
                         packages={d.metadata["Name"]:d.version for d in dist.distributions()}),
               spark=json.loads(runtime),gpu=gpu,container_reference=image,
               container_id=get("runtime.json")["container"])
    for d in (env["host"],env["spark"]):
        assert all(re.fullmatch("[a-zA-Z0-9_.+-]+",k) and re.fullmatch("[a-zA-Z0-9_.+!-]+",v)
                   for k,v in d["packages"].items())
    (ARCH/"index/environment.json").write_bytes(data_bytes(env))


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
