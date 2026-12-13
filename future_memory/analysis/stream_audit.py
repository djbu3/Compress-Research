"""Independent evaluation-only replay of cached actions. No snapshots flow into the builders."""
from itertools import combinations
from stream import make, METHODS
from lib9 import Path, read, dump, avg, interval, group, table

DEST=Path('results/typed')
DEST.mkdir(exist_ok=True)
def test(history, sel, method):
    # Existence of a witness independently per projection when bindings aren't stored.
    keys=list(sel)
    if method=='latest':
        history=history[-1:]
    k=min(len(keys),{'pair':2,'fields':1}.get(method,len(keys)))
    return all(any(all(row[i]==sel[i] for i in mask) for row in history)
               for mask in combinations(keys,k))
def match(versions,q,m):
    return [i for i,H in enumerate(versions) if test(H,q,m)]
def advance(versions,selected,field,v):
    if len(selected)!=1:return False
    history=versions[selected[0]]
    z=list(history[-1])
    changed=z[field]!=v
    z[field]=v
    history.append(z)
    return changed

def audit(cases,probes,trace):
    fam=cases[0]['family']
    seed=cases[0]['seed']
    people,plans,initial,source=make(seed,fam)
    assert len(initial)==56
    mtrace=group(trace,'method')
    p=group(probes,'method')
    for case in cases:
        m=case['method']
        assert case['linked']==avg(z['exact'] for z in p[m,] if len(z['truth'])==1)
        steps=mtrace[m,]
        assert len(steps)==8
        ref=[list(h) for h in source]
        model=[list(h) for h in source]
        for i,e in enumerate(steps):
            assert i==e['step'] and steps[i]['op']==mtrace['log',][i]['op']
            cues,field,val=e['op']
            q={int(k):v for k,v in cues.items()}
            gold=match(ref,q,'log')
            found=match(model,q,m)
            assert gold==e['truth'] and found==e['found']
            if seed==972201 and m=='pair' and i==4:
                dump(DEST/'pair_failure.json',dict(seed=seed,step=i,plans=plans,versions=ref,edit=e))
            target=len(gold)==1
            attempt=len(found)==1
            differs=int(found!=match(ref,q,m))
            changed=advance(ref,gold,field,val)
            updated=advance(model,found,field,val)
            errs=sum(a[-1]!=b[-1] for a,b in zip(ref,model))
            assert errs==e['wrong_records']
            wrong=int(target and attempt and gold!=found)
            miss=int(target and not attempt)
            false=int(attempt and not target)
            assert e['action']==1-wrong-miss-false
            editclass=('change' if changed else 'repeat') if target else ('ambiguous' if gold else 'empty')
            e.update(editclass=editclass,changed=int(changed),updated=int(updated),miss=miss,
                     false=false,wrong=wrong,wrong_update=false*int(updated),propagated_set_difference=differs)
        assert case['action']==avg(e['action'] for e in steps)
        assert case['clean']==(errs==0)
        case.update(all_actions=int(all(e['action'] for e in steps)),
            chronological_effect=int(ref==model),
            existential_effect=int(all(set(map(tuple,a))==set(map(tuple,b)) for a,b in zip(ref,model))),
            changed_action=avg(e['action'] for e in steps if e['changed']))

def main():
    cases=[];edits=[]
    for fn in sorted(Path('results/eval').glob('*.gz')):
        for block in read(fn):
            audit(*block)
            cases.extend(block[0])
            edits.extend(block[-1])
    assert len(cases)==96*8 and len(edits)==96*8*8
    table(DEST/'history.csv',cases)
    table(DEST/'edits.csv',edits)
    def counts(a,dims,keys):
        out=[]
        for ix,rows in group(a,dims).items():
            d=dict(zip(dims.split(),ix))
            d.update(n=len(rows),**{k:sum(x[k] for x in rows) for k in keys.split()})
            out.append(d)
        return out
    for name,dims in [('true_class','family method editclass'),('step_class','family method step editclass'),('edit_totals','family method')]:
        table(DEST/(name+'.csv'),counts(edits,dims,'changed updated exact action miss false wrong wrong_update propagated_set_difference'))
    table(DEST/'endpoints.csv',counts(cases,'family method','clean ever_error all_actions chronological_effect existential_effect'))
    contrasts=[]
    for (f,),A in group(cases,'family').items():
        g={(z['method'],z['seed']):z for z in A}
        for m in METHODS:
            for b in ['latest','fields','ordered']:
                if b==m:continue
                for metric in 'linked exact action clean all_actions bytes zlib tokens changed_action'.split():
                    vals=[(g[m,s][metric],g[b,s][metric]) for s in sorted({z['seed'] for z in A})]
                    contrasts.append(dict(family=f,method=m,baseline=b,metric=metric,n=len(vals),
                                          **interval([x-y for x,y in vals])))
    table(DEST/'paired.csv',contrasts)
    print(len(cases),'method-histories,',len(edits),'edit replay rows verified')
if __name__=='__main__':main()
