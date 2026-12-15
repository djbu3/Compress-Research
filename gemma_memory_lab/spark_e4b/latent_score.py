"""Read-only diagnostics. Decoder and intervention sites are frozen by the worker receipt."""
from pathlib import Path
import hashlib
import json
import numpy as np
from jobs import get,result
from execute import answer
from board import MODELS
from panels import HERE
from latent_inputs import generate
from operation import plan as training
from polarity import plan as transfer
from mechanism_score import interval
from operation_score import discrimination

LAYERS=(1,6,12,18,24,30,36,40,42)
SITES=(12,24,36)
KINDS=("matched","transported","rotated")


def checksum(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(names):
    root=Path("latent")
    m=get(root/"manifest.json")
    assert m["model"]==MODELS["g"] and m["binary_rows"]==[26915,7018]
    assert tuple(m["layers"])==LAYERS and tuple(m["sites"])==SITES and tuple(m["conditions"])==KINDS
    assert m["worker"]==checksum(HERE/"latent_forward.py")
    assert m["base"]==checksum(root/"latent_base.py")
    for k,p in (("tokenizer","tokenizer.json"),("template","chat_template.jinja")):
        assert m[k]==get(HERE/"receipt.json")["hashes"][p]
    # An isolated synthetic replay has no access to natural prompts.
    natural = not set(names).issubset({"operation", "polarity", "patch"})
    for key,items in generate(include_natural=natural):
        path=root/(key+".inputs")
        assert m["inputs"][key]==checksum(path) and get(path)==items
    out={}
    for name in names:
        path=root/(name+".npz")
        if (root/"artifacts.json").exists():
            assert get(root/"artifacts.json")[name]==checksum(path)
        with np.load(path,allow_pickle=False) as z:
            out[name]={k:z[k].astype(np.float32) if z[k].dtype==np.float16 else z[k] for k in z}
        if name!="patch":
            h=out[name]["state"]
            assert h.shape==(len(get(root/(name+".inputs"))),len(LAYERS),2560)
            assert np.allclose(np.linalg.norm(h,axis=2),1,atol=.001)
    return out


def normalize(x):
    return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))


def ridge(x,y,z,standard=False):
    """Dual linear ridge. Only fit examples define the mean, scale, intercept and coefficients."""
    a,b=np.asarray(x,dtype=np.float64),np.asarray(z,dtype=np.float64)
    m=a.mean(0)
    a,b=a-m,b-m
    if standard:
        scale=np.maximum(a.std(0),1e-7)*np.sqrt(a.shape[1])
        a,b=a/scale,b/scale
    else:
        a,b=normalize(a),normalize(b)
    avg=y.mean(0)
    weights=np.linalg.solve(a@a.T+np.eye(len(a)),y-avg)
    return np.clip((b@a.T)@weights+avg,0,1)


def targets(split):
    cases=(training() if split=="operation" else transfer())[0]
    labels=[]
    for offset in range(0,len(cases),4):
        for opposite in [0,1]:
            for w in cases[offset:offset+4]:
                s=w.first if split=="operation" else w.initial
                i=s^opposite
                labels.append((i,w.toggle,i^w.toggle))
    return np.asarray(labels)


def patch_stats(batch,y,regular):
    idx=batch["index"]
    actual=batch["margin"].astype(np.float64)
    assert actual.shape==(256,10)
    assert np.all((idx//8//2)%2==0)
    assert np.array_equal(y[idx^2],1-y[idx])
    goal=1-y[idx]
    sign=2*goal-1
    base=actual[:,0]
    valid=base!=0
    orig=(base>0)==y[idx]
    initial=valid&orig
    out=dict(n=len(idx),baseline_correct=int(sum(initial)),
             ties=int(sum(~valid)),repack_changes=int(sum(np.sign(base)!=np.sign(regular[idx]))),effects={})
    for pos,layer in enumerate(SITES):
        z=actual[:,1+3*pos:4+3*pos]
        wins=((z>0)==goal[:,None])&(z!=0)
        effects={}
        for k,j in zip(KINDS,range(3)):
            d=(z[:,j]-base)*sign
            effects[k]=dict(counterfactual_correct=int(wins[:,j].sum()),ties=int(sum(z[:,j]==0)),
                           flips=int(sum(z[:,j]*base<0)),correct_flip=int(sum(initial&wins[:,j])),
                           target_direction=int(sum(d>0)),same_margin=int(sum(d==0)),
                           avg_signed_change=float(d.mean()),median_signed_change=float(np.median(d)))
        for i,j in ((0,2),(1,2),(0,1)):
            k=KINDS[i]+"_vs_"+KINDS[j]
            effects[k]=dict(interval((wins[:,i].astype(float)-wins[:,j]).reshape(-1,8).mean(1)),
                            fixes=int(sum(wins[:,i]&~wins[:,j])),losses=int(sum(wins[:,j]&~wins[:,i])))
        out["effects"][str(layer)]=effects
    return out


def semantic():
    data=read(("operation","polarity","patch"))
    fit,test=data["operation"],data["polarity"]
    y=targets("polarity")
    training_y=targets("operation")
    margin=test["metrics"][:,3]
    right=((margin>0)==y[:,2])&(margin!=0)
    correct=y[:,2]
    # vLLM answers and the separate Transformers pass need not be bitwise identical.
    _,seq=transfer()
    g={tuple(v):{"YES":1,"NO":0}.get(answer(r)) for (_,_,v),r in zip(seq,result("g","polarity"),strict=True)}
    archived=np.asarray([g[tuple(v)] for v,_ in get("latent/polarity.inputs")])
    top=test["metrics"][:,4]
    assert not np.any(archived==None)
    out=dict(archived_correct=int(sum(archived==correct)),changed_vs_archived=int(sum(archived!=(margin>0))),
             full_logits_correct=int(sum(top==np.where(correct,26915,7018))),
             full_vs_binary=int(sum(top!=np.where(margin>0,26915,7018))),
             n=len(y),training=len(training_y),native_binary_correct=int(sum(right)),native_ties=int(sum(margin==0)),
             yes_no_top=int(sum(np.isin(test["metrics"][:,4],[26915,7018]))),
             confidence_auc=discrimination([(int(v),float(s)) for v,s in zip(right,np.abs(margin))]),
             layers={},patch=patch_stats(data["patch"],correct,margin))
    for j,layer in enumerate(LAYERS):
        p=ridge(fit["state"][:,j],training_y,test["state"][:,j])
        ok=(p>.5)==y
        ok[p==.5]=False
        both=ok[:,:2].all(1)
        state=ok[:,2]
        h=test["state"][:,j].reshape(-1,4,2560)
        # Cosine between same-orientation initial state contrasts before and after the action.
        c=(normalize(h[:,2]-h[:,0])*normalize(h[:,3]-h[:,1])).sum(-1)
        def agreement(q):
            return discrimination([(int(a),float(b)) for a,b in zip(right,np.where(margin>0,q,1-q))])
        fixed=((p[:,0]>.5)^(p[:,1]>.5))==correct
        def paired(v):
            return interval((v.astype(float)-right).reshape(-1,8).mean(1))
        out["layers"][str(layer)]=dict(
                final_agreement_auc=agreement(p[:,2]),
                composition_agreement_auc=agreement(p[:,0]+p[:,1]-2*p[:,0]*p[:,1]),
                final_vs_native=paired(state),composite_vs_native=paired(fixed),
                composite_fixes=int(sum(fixed&~right)),composite_losses=int(sum(right&~fixed)),
                initial=int(sum(ok[:,0])),toggle=int(sum(ok[:,1])),
                final=int(sum(state)),both=int(sum(both)),both_among_errors=int(sum(both&~right)),
                final_among_errors=int(sum(state&~right)),native_right_probe_wrong=int(sum(right&~state)),
                composite=int(sum(((p[:,0]>.5)^(p[:,1]>.5))==correct)),
                brier=[round(float(v),5) for v in ((p-y)**2).mean(0)],
                contrast_cos=float(c.mean()),positive_cos=int(sum(c>0)),quartets=len(c))
    return out


def geometry(h):
    # All residuals are unit-normalized. No target text is used for the chord.
    steps=np.diff(h,axis=1)
    delta=normalize(steps)
    chord=h[:,-1]-h[:,0]
    local=(delta[:,1:]*delta[:,:-1]).sum(-1)
    aim=(delta*normalize(chord)[:,None]).sum(-1)
    return np.stack([np.linalg.norm(steps,axis=-1).sum(1),np.linalg.norm(chord,axis=-1),
        aim.mean(1),aim.min(1),local.mean(1),local.std(1)],axis=-1)


if __name__=="__main__":
    print(json.dumps(semantic(),indent=2))
