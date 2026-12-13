"""Decision curves and fresh-world comparison. No pretrained language inference."""
from forks import *
import itertools
def optimal(p,m,q,price):
    # unconditional arrival masses m_j, conditional late accuracy q.
    surv=1.;values=[0.]
    for v in m:
        values.append(values[-1]+v*(q-p)-price*surv)
        surv-=v
    best=max(range(len(values)),key=values.__getitem__)
    # Bellman recursion in unconditional probability units.
    val=0.;marginal=[]
    for j in range(3,-1,-1):
        v=m[j]*(q-p)-price*(1-sum(m[:j]))+val
        marginal.append(int(v>0));val=max(0,v)
    assert abs(val-max(values))<1e-9
    # Enumerate every wait/stop plan. Later choices cannot restore a discarded key.
    allvalues=[]
    for b in itertools.product((0,1),repeat=4):
        total=0.
        for k,d in enumerate([*m,1-sum(m)]):
            cutoff=b.index(0) if 0 in b else 4
            total+=d*((q-p if k<cutoff else 0)-price*min(k+1,cutoff))
        allvalues.append(total)
    assert abs(val-max(allvalues))<1e-9
    return best,val
def model(fit,q=None):
    data=rows('results/training.csv')
    acc=avg(int(r['later']) for r in data if r['delay'])
    out={}
    for e,h,d in itertools.product((0,1),repeat=3):
        k=f'{e}{h}{d}'
        p=(.62,.9)[e];rho=(.15,.9)[h]
        a,b=(.25,.75) if d else (.75,.25)
        posterior=p*a/(p*a+(1-p)*b)
        rates=[rho*w for w in (.2,.2,.25,.35)]
        if fit:
            posterior=avg(r['initial'] for r in data if r['cell']==k)
            subset=[r for r in data if int(r['track'])==h]
            rates=[avg(r['delay']==str(j) for r in subset) for j in range(1,5)]
        out[k]=(posterior,rates,q if q!=None else acc if fit else .96)
    return out
def policy(m,price,mode):
    c={}
    for k,(p,v,q) in m.items():
        flip=p<.5;acc=max(p,1-p)
        stop,val=optimal(acc,v,q,price)
        stop={'initial':0,'all':4}.get(mode,stop)
        c[k]=[int(flip),stop]
    return c
def direct(obs,packets,pol):
    rec=[];bit=0
    packed=all(d==4 for _,d in pol.values())
    for j,o in enumerate(obs):
        flip,until=pol[cell(o)]
        r=fact(o);r[5]^=flip
        if packed:bit|=o.key<<j
        elif until:r.extend((o.key,until))
        rec.append(r)
    hdr=bit.to_bytes((len(rec)+7)//8,'little').hex() if packed else ''
    state=ser(rec,hdr);sizes=[];wait=0
    for t,packet in enumerate(packets,1):
        sizes.append(len(state))
        rec,hdr=json.loads(state);bit=int.from_bytes(bytes.fromhex(hdr),'little')
        # For packed-all the map remains allocated, even for addresses already used.
        wait+=sum((bool(hdr) or len(r)>6) for r in rec)
        for j,kind,val in packet:
            assert kind=='badge'
            if hdr:rec[j][5]=val^((bit>>j)&1)
            elif len(rec[j])>6:rec[j][5]=val^rec[j][6];rec[j]=rec[j][:6]
        for j,r in enumerate(rec):
            if len(r)>6 and t==r[-1]:rec[j]=r[:6]
        state=ser(rec,hdr if t<4 else '')
    return state,avg(sizes),wait/len(rec)
def run():
    exact=[]
    for p,r,q in itertools.product([.62,.9,.99],[.15,.9],[.96,.55]):
        for price in [0,.005,.02,.05]:
            m=[r*a for a in (.2,.2,.25,.35)]
            t,v=optimal(p,m,q,price)
            exact.append(dict(initial=p,chance=r,reliability=q,fee=price,deadline=t,utility_gain=v))
    table('results/exact.csv',exact)
    arms={'first':{k:[0,0] for k in model(0)},'revise':{k:[0,4] for k in model(0)}}
    m=model(1)
    arms.update(early=policy(m,0,'initial'),early_revise=policy(m,0,'all'))
    for price in [0,.005,.02,.05]:
        arms[f'fit{price}']=policy(m,price,'stop')
        arms[f'known{price}']=policy(model(0),price,'stop')
    arms['bad_oracle']=policy(model(0,.55),0,'stop')
    dump('results/stopping_table.json',arms)
    data=[]
    for view in ['base','bad']:
        for seed in range(28000,28128):
            w=forks(seed,view);targets=paths(w)
            for k,pol in arms.items():
                ts=now();state,bs,used=direct(w.initial,w.packets,pol);dt=(now()-ts)*1000
                rs=materialize(state)
                chosen=retrieve(state,w.questions)
                forced=constrained(state,w.questions,False)
                data.append(dict(view=view,seed=seed,policy=k,exact=avg(a==b for a,b in zip(rs,w.truth)),paths=avg(a==b for a,b in zip(chosen,targets)),forced=avg(a==b for a,b in zip(forced,targets)),avgbytes=bs,wait=used,ms=dt))
    table('results/stopping_worlds.csv',data)
    res=[]
    for (v,k),group0 in group(data,'view policy').items():
        ref=[r for r in data if r['view']==v and r['policy']=='early_revise']
        res.append(dict(view=v,policy=k,**means(group0,'exact paths forced avgbytes wait ms'),**interval([a['exact']-b['exact'] for a,b in zip(group0,ref,strict=True)])))
    table('results/stopping.csv',res)
if __name__=='__main__':run()
