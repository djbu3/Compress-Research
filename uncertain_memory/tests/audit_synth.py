"""Independent Study 8 scorer, state replayer and two post hoc structure controls.

Does not import decisions.py or simulate.py. The public world generator and deployed
tokenizer are shared. No model inference or optimization.
"""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
from statistics import fmean
import sys
import time
import zlib
from tokenizers import Tokenizer
from worlds import synthetic

P = Path('results')
ARMS = 'always raw factor both defer map packed wait1 wait2 wait3 confidence channel conflict simple error learn3 learn9 learn18'.split()
REGIMES = 'base named silent certain flip bad clean'.split()
T = Tokenizer.from_file('../Five_Second_Memory_20261213/five_second_memory/assets/tokenizer.json')
COUNT = Counter()


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':'))


@lru_cache(maxsize=60000)
def size(s):
    return len(s.encode()),len(zlib.compress(s.encode(),6)),len(T.encode(s,add_special_tokens=False).ids)


def edge(a,b,k,m,s,i):
    assert i in (0,1)
    return [a,b,k,m,s] if not i else [b,a,k,m,s]


def resolve(rows,start,roles,undirected=False):
    route=[]
    for role in roles:
        found=[]
        for a,b,k,t,s in rows:
            if k != role:
                continue
            if a == start:
                found.append([a,b,k,t,s])
            if b == start and undirected:
                found.append([b,a,k,t,s])
        if len(found)!=1:
            return []
        route.extend(found)
        start=found[0][1]
    return route


def majority(edges):
    """Orient each connected path by majority agreement, never seeing questions."""
    nodes=Counter(z for e in edges for z in e[:2])
    assert sorted(nodes.values())==16*[1]+16*[2]
    remaining=list(edges)
    fixed=[]
    while remaining:
        anchor=min(x for e in remaining for x in e[:2] if nodes[x]==1)
        proposed=[]
        votes=0
        while True:
            incident=[e for e in remaining if anchor in e[:2]]
            if not incident:
                break
            (e,)=incident
            remaining.remove(e)
            first=anchor==e[0]
            votes+=first
            oriented=e if first else [e[1],e[0],*e[2:]]
            proposed.append(oriented)
            anchor=oriented[1]
        assert len(proposed)==3
        fixed.extend(proposed if votes>=2 else [[e[1],e[0],*e[2:]] for e in proposed])
    return fixed


def check_shortcuts():
    for view in REGIMES:
        saved=json.load(gzip.open(P/f'sim_{view}.json.gz'))
        by=defaultdict(list)
        for i in range(9000,9064):
            w=synthetic(i,view)
            original=[edge(o.x,o.y,o.kind,o.month,o.sign,o.guess) for o in w.initial]
            unbound=[[o.x,o.y,o.kind,o.month,o.sign] for o in w.initial]
            denoised=majority(original)
            truths=[list(y) for y in w.truth]
            by['majority_bind'].append(fmean(e in truths for e in denoised))
            by['undirected_bytes'].append(len(encode([unbound,'']).encode()))
            by['undirected_z'].append(len(zlib.compress(encode([unbound,'']).encode(),6)))
            by['majority_z'].append(len(zlib.compress(encode([[[*e,int([e[0],e[1],*e[2:]] not in denoised)] for e in unbound],'']).encode(),6)))
            for a,roles in w.questions:
                target=resolve(truths,a,roles)
                assert len(target)==3
                assert resolve(unbound,a,roles,True)==target
                by['shortcut_paths'].append(1)
                by['majority_paths'].append(int(resolve(denoised,a,roles)==target))
        for r in saved['rows']:
            if r['policy'] in ('always','map'):
                for k in ('paths','exact'):
                    by[r['policy']+'_'+k].append(r[k])
        print(view, {k:round(fmean(v),6) for k,v in by.items()},flush=True)


if __name__=='__main__' and '--shortcut' in sys.argv:
    check_shortcuts()
    sys.exit(0)


def cell(o):
    return f'{int(o.conf >= .80)}{o.track}{o.disagree}'


def mapping(o,arm,policy):
    if arm in ('always','raw','defer','factor','both'):
        return False
    if arm.startswith('wait') or arm in ('map','packed'):
        return True
    if arm=='confidence':
        return o.conf < .80
    if arm=='channel':
        return bool(o.track)
    if arm=='conflict':
        return bool(o.disagree)
    if arm=='simple':
        return bool(o.track and o.conf < .80)
    err,gain=policy[cell(o)]
    if arm=='error':
        return err > .22
    assert arm in ('learn3','learn9','learn18')
    return gain > int(arm[5:])*.01


def packet_map(w):
    out={}
    for t,packets in enumerate(w.packets,1):
        for index,kind,value in packets:
            assert index not in out and kind in ('name','badge')
            out[index]=(t,kind,value)
    return out


def answer(o,packet):
    _,kind,val=packet
    if kind=='name':
        return (o.x,o.y).index(val)
    assert kind=='badge' and val in (0,1)
    return o.key if val==0 else 1-o.key


def observations(w):
    p=packet_map(w)
    for j,(o,g) in enumerate(zip(w.initial,w.truth,strict=True)):
        gold=int(o.y==g[0])
        assert [o.x,o.y]==sorted(g[:2])
        assert (o.kind,o.month,o.sign)==g[2:]
        assert o.copies in (1,2)
        assert all(x in o.text for x in (o.kind,o.x,o.y,('January','April')[o.month],('confirmed','possible','denied')[o.sign]))
        assert 'Badge A is '+(o.x,o.y)[o.key] in o.text
        assert 'attributed to '+(o.x,o.y)[o.guess] in o.text
        pre=int(o.guess==gold)
        post=int(answer(o,p[j])==gold) if j in p else pre
        gain=post-pre if j in p and p[j][1]=='badge' else 0
        yield dict(cell=cell(o),conf=o.conf,track=o.track,disagree=o.disagree,initial=pre,later=post,
                   gain=gain,delay=p[j][0] if j in p else None,received=int(j in p))


def learn():
    records=list(csv.DictReader(open(P/'training.csv')))
    assert len(records)==80*24
    bins=defaultdict(list)
    for i in range(80):
        for j,d in enumerate(observations(synthetic(8000+i))):
            r=records[i*24+j]
            assert int(r['seed'])==i
            assert all(r[k]==('' if v is None else str(v)) for k,v in d.items())
            bins[d['cell']].append((d['initial'],d['gain']))
    table={k:[1-fmean(x for x,y in a),fmean(y for x,y in a)] for k,a in bins.items()}
    assert len(table)==8 and table==json.loads((P/'policy.json').read_text())
    return table


def reconstruct(obs,packets,arm,t,keep):
    """Construct state directly at t from its public prefix. No policy deployment calls."""
    packed=bytearray((len(obs)+7)//8) if arm=='packed' and t<4 else bytearray()
    for_store=[]
    expire=int(arm[-1]) if arm.startswith('wait') else 4
    for j,o in enumerate(obs):
        fields=[o.x,o.y,o.kind,o.month,o.sign]
        stmt=packets.get(j)
        observed=stmt and stmt[0]<=t
        updated=o.guess
        if observed and (stmt[1]=='name' or stmt[0]<=expire and (keep[j] or arm in ('raw','both','defer','factor'))):
            updated=answer(o,stmt)
        current=[*fields,updated]
        if arm in ('raw','both','factor') or (arm=='defer' and t<4 and not observed):
            raw=[*fields,o.guess,o.key,o.track,o.conf,o.disagree,o.text]
            notices=[list(stmt[1:])] if observed else []
            for_store.append([arm,[raw]*(1 if arm=='factor' else o.copies),o.copies,notices,current if arm=='both' else None])
        else:
            if arm=='packed':
                if packed:
                    packed[j//8]+=o.key*(2**(j%8))
            elif keep[j] and t<expire and not (observed and stmt[1]=='badge'):
                current.append(o.key)
            for_store.append(current)
    return encode([for_store,packed.hex()])


def decode(state):
    """All decisions at retrieval must be possible from just the stored string."""
    rows,mask=json.loads(state)
    assert len(rows)==24 and (len(mask)==6 or mask=='')
    for r in rows:
        if len(r) in (6,7):
            yield edge(*r[:6])
            continue
        label,frames,count,notices,extra=r
        assert len(frames)==(1 if label=='factor' else count)
        assert all(f==frames[0] for f in frames)
        a,b,k,m,s,g,key,channel,conf,disagree,text=frames[0]
        if notices:
            ((kind,v),)=notices
            if kind=='badge':
                label_a=text.split('Badge A is ')[1].split(',')[0]
                g=int((label_a==a)==(v==1))
            else:
                g=[a,b].index(v)
        assert extra==([a,b,k,m,s,g] if label=='both' else None)
        yield edge(a,b,k,m,s,g)


def check_row(w,p,arm,table,trace):
    keep=[mapping(o,arm,table) for o in w.initial]
    states=[reconstruct(w.initial,p,arm,t,keep) for t in range(5)]
    if trace is not None:
        assert states==trace['states']
        states=trace['states']
        COUNT['saved states']+=5
    else:
        COUNT['other states']+=5
    first=list(decode(states[0]))
    last=list(decode(states[-1]))
    gold=[list(a) for a in w.truth]
    a=[int(x==g) for x,g in zip(first,gold,strict=True)]
    b=[int(x==g) for x,g in zip(last,gold,strict=True)]
    targets=[resolve(gold,*q) for q in w.questions]
    outputs=[resolve(last,*q) for q in w.questions]
    if trace is not None:
        assert trace['raw0']==a and trace['raw1']==b
        assert trace['targets']==targets and trace['selected']==outputs
        COUNT['saved path decisions']+=len(outputs)
    av=[all(edge in last for edge in z) for z in targets]
    paths=[x==y for x,y in zip(outputs,targets,strict=True)]
    assert all(len(y)==3 for y in targets) and paths==av
    for z in targets:
        COUNT['target token counts '+str(size(encode(z))[2])]+=1
    bytes_,z,toks=map(list,zip(*(size(r) for r in states)))
    return dict(initial=fmean(a),exact=fmean(b),paths=fmean(paths),any_support=fmean(av),
                correct_graph=int(all(b)),
                path48=fmean(x and size(encode(v))[2]<=48 for x,v in zip(paths,outputs)),
                path96=fmean(x and size(encode(v))[2]<=96 for x,v in zip(paths,outputs)),
                b0=bytes_[0],z0=z[0],tok0=toks[0],bfinal=bytes_[4],zfinal=z[4],tokfinal=toks[4],
                avgbytes=fmean(bytes_[:4]),zavg=fmean(z[:4]),avgtokens=fmean(toks[:4]),
                changes=sum(x!=y for x,y in zip(states[:-1],states[1:])),
                rescued=fmean(i<j for i,j in zip(a,b)),harmed=fmean(i>j for i,j in zip(a,b)),
                selected=1. if arm in ('raw','both','defer','factor') else fmean(keep))


def compare(d,t):
    for k,v in d.items():
        assert math.isclose(float(t[k]),v,abs_tol=1e-10),(k,t[k],v)


def calibration(diag):
    for target in ('error','rescue'):
        for signal in ('conf','track','disagree','pred_err','pred_gain'):
            p=[min(1.,max(0.,(1-z[signal] if signal=='conf' else z[signal]))) for z in diag]
            y=[1-z['initial'] if target=='error' else int(z['gain']>0) for z in diag]
            stats=dict(n=len(y),prevalence=fmean(y),forecast=fmean(p),brier=fmean((x-b)**2 for x,b in zip(p,y)))
            by=Counter()
            for v,yi in zip(p,y):
                by[min(9,int(10*v))]+=v-yi
            stats['ece']=sum(abs(v) for v in by.values())/len(y)
            pos=Counter(x for x,b in zip(p,y) if b)
            neg=Counter(x for x,b in zip(p,y) if not b)
            if pos and neg:
                stats['auc']=sum((1 if v>w else .5 if v==w else 0)*a*b for v,a in pos.items() for w,b in neg.items())/(pos.total()*neg.total())
            yield signal,target,stats


def verify():
    start=time.perf_counter()
    assert __debug__
    policy=learn()
    aggregates={(r['regime'],r['policy']):r for r in csv.DictReader(open(P/'sim.csv'))}
    risk={(r['regime'],r['signal'],r['target']):r for r in csv.DictReader(open(P/'risk.csv'))}
    for view in REGIMES:
        saved=json.load(gzip.open(P/f'sim_{view}.json.gz'))
        results={(r['seed'],r['policy']):r for r in saved['rows']}
        traces={(r['seed'],r['policy']):r for r in saved['traces']}
        assert len(results)==len(saved['rows'])==64*18
        assert len(traces)==len(saved['traces'])==2*18
        assert len(saved['diag'])==64*24
        totals=defaultdict(list)
        for seed in range(9000,9064):
            w=synthetic(seed,view)
            p=packet_map(w)
            for j,d in enumerate(observations(w)):
                err,gain=policy[d['cell']]
                assert saved['diag'][(seed-9000)*24+j]==dict(regime=view,seed=seed,pred_err=err,pred_gain=gain,**d)
                COUNT['correction opportunities']+=1
                COUNT['notices']+=d['received']
            for arm in ARMS:
                t=traces[seed,arm] if seed<9002 else None
                measures=check_row(w,p,arm,policy,t)
                logged=results[seed,arm]
                assert logged['regime']==view
                compare(measures,logged)
                for m in ('ms_write','us_query'):
                    assert logged[m]>0
                    measures[m]=logged[m]
                totals[arm].append(measures)
                COUNT['policy-history rows']+=1
        for arm,z in totals.items():
            compare({k:fmean(d[k] for d in z) for k in z[0]},aggregates[view,arm])
            COUNT['mean rows']+=1
        for sig,target,d in calibration(saved['diag']):
            r=risk[view,sig,target]
            compare(d,r)
            if 'auc' not in d:
                assert r['auc']==''
            COUNT['calibration rows']+=1
        print(view,'validated',round(time.perf_counter()-start,3),'s',flush=True)
    print(dict(COUNT),'elapsed_s',round(time.perf_counter()-start,3),flush=True)


if __name__=='__main__':
    verify()
    check_shortcuts()
