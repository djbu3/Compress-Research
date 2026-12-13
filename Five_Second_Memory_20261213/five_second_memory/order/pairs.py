"""Mirrored role chains. All gold graph operations in this file are diagnostic only."""
import bench as B,rank,store,world,numpy as np,random,itertools as it,sys,csv,json,resource
from neural import study as ns
from neural.adapter import load
from collections import defaultdict
from time import perf_counter as now
from pathlib import Path
def perturb(s,seed):
    f=list(it.chain.from_iterable(s))
    m={a:b for a,r,b,_,_ in f if r=='mentor'}
    p={a:b for a,r,b,_,_ in f if r=='partner'}
    names=sorted(p);r=random.Random('perm394/'+str(seed));p=p.copy()
    for _ in range(50):
        x,y=r.sample(names,2)
        if p[y] not in (x,m[x]) and p[x] not in (y,m[y]):p[x],p[y]=p[y],p[x]
    return [[(a,r,p[a] if r=='partner' else o,t,h) for a,r,o,t,h in row] for row in s]
def gold(facts,x,roles):
    routes=[];desc=x
    for r in [*roles,'pet']:
        matches=[f for f in facts if f[:2]==(x,r)]
        assert len(set(f[2] for f in matches))==1
        routes.append(matches)
        if r=='pet':break
        x=matches[0][2];desc=('the mentor named by ' if r=='mentor' else 'the project partner chosen by ')+desc
    return 'What was the name of the pet of '+desc+'?',x,matches[0][2],list(it.product(*routes))
def learned(I,q,key,M):
    # Executable policy, no access to gold or variant.
    text=q;mode={'adverse':'deep','deepbit':'hidden','abstain':'hidden'}.get(key,key)
    if key=='adverse' and q.index('partner')<q.index('mentor'):
        text=q.replace('the project partner chosen by the mentor named by','the mentor named by the project partner chosen by')
    start=next(I.people[w] for w in rank.words(text) if w in I.people)
    prog,_=ns.predict(mode,M[mode],text,I.people)
    if key=='deepbit' and sorted(prog[:2])==[1,2]:
        first=2 if text.index('partner')>text.index('mentor') else 1
        prog=first,3-first,prog[-1]
    progs=[prog]
    if key=='abstain':progs.append((prog[1],prog[0],prog[2]))
    out=[]
    for a,b,c in progs:
        who,slots=ns.arms(I,start,(a,b),mode)
        out.extend(slots+ns.terminal(I,who,c,[],mode))
    return np.asarray(list(dict.fromkeys(out+rank.ix(I.query(text)[1]).tolist())))
def exhaustive(ids,by,c):
    labels=sorted(set().union(*[set(s) for group in ids for s in group]))
    best=[10**7]*3
    for flags in it.product((0,1),repeat=len(labels)):
        subset={i for i,z in zip(labels,flags) if z};cost=sum(int(c[i]) for i in subset)
        ok=[any(g<=subset for g in group) for group in ids]
        for j,cond in enumerate(ok+[all(ok)]):
            if cond:best[j]=min(cost,best[j])
    return best
def trial(seed,family,mut,M):
    raw=world.make(seed,family)[0]
    if mut:raw=perturb(raw,seed)
    I,meta=B.build(raw,'atomic');ns.prepare(I);by=B.witnesses(I.docs);yes=[]
    for subject in sorted(I.by):
        pair=[gold(I.facts,subject,role) for role in [('mentor','partner'),('partner','mentor')]]
        if any(y==subject for q,y,t,p in pair):continue
        assert sorted(rank.words(pair[0][0]))==sorted(rank.words(pair[1][0]))
        ids=[[{min(by[f]) for f in g} for g in paths] for _,_,_,paths in pair]
        unions=[a|b for a,b in it.product(*ids)]
        prices=lambda opts:min(sum(int(I.c[i]) for i in s) for s in opts)
        c,d,u=map(prices,ids+[unions])
        assert exhaustive(ids,by,I.c)==[c,d,u]
        assert max(c,d)<u
        def ceiling(b):return 0.5*(float(min(c,d)<=b)+float(u<=b))
        for i,(text,who,val,paths) in enumerate(pair):
            y=pair[1-i]
            assert not any(g<=h for g in ids[i] for h in ids[1-i])
            wrong_ids=min(ids[1-i],key=lambda z:sum(int(I.c[j]) for j in z))
            forced_ids=min(ids[i],key=lambda z:sum(int(I.c[j]) for j in z))
            grams=[]
            for n in [1,2,3,4]:
                def grams_of(t):
                    seq=rank.words(t);return sorted(zip(*(seq[j:] for j in range(n))))
                grams.append(int(grams_of(text)==grams_of(y[0])))
            row=dict(correct=int(any(g<=forced_ids for g in ids[i])),wrong=int(any(g<=wrong_ids for g in ids[i])),grams=grams,seed=seed,family=family,mut=mut,subject=subject,i=i,question=text,terminal=who,
                     same=int(who==y[1]),sameval=int(val==y[2]),c=c,d=d,u=u,k=min(map(len,unions)),upper80=ceiling(80),upper128=ceiling(128),
                     upperpre=ceiling(u-1),upperat=ceiling(u),separate80=(int(c<=80)+int(d<=80))/2)
            for key in ['linear','hidden','phrase','deep','adverse','deepbit','abstain']:
                t=now();order=learned(I,text,key,M);row[key+'ms']=1000*(now()-t)
                z=B.grade(order,paths,by,I.c);row[key]=z['b80'];row[key+'128']=z['b128'];row[key+'top']=list(map(int,order[:8]))
            yes.append(row)
        for key in ['linear','hidden','abstain']:
            for cut in (80,128):
                a,b=yes[-2:];assert a[key+'top']==b[key+'top']
                assert (a[key+('128' if cut==128 else '')]+b[key+('128' if cut==128 else '')])/2<=ceiling(cut)
    return yes
def run(stage,part):
    start=now();M={k:load(k) for k in ['linear','hidden','phrase','deep']}
    rows=[]
    for seed,h in B.block(stage,part):
        for mut in (0,1):rows.extend(trial(seed,h,mut,M))
    out=dict(rows=rows,t=now()-start,peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    B.writegz(f'order/{stage}{part}.gz',out)
    print(stage,part,len(rows),out['t'])
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]))
