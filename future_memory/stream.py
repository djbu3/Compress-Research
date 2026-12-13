"""Fully observed typed changes. No query-generating code inside update, match or linked."""
from lib9 import *
import random,itertools,sys,resource
METHODS='log atom delta ordered distinct pair fields latest'.split()
def freeze(o):return enc(o)
def history(m,s):
    # ephemeral materialization, one list per plan. Entry 0 of s is fixed profile and plan names
    n=len(s[0][1]);d=[[] for _ in range(n)]
    if m=='log':
        for i,*v in s[1]:d[i].append(v)
    elif m=='atom':
        for t,i,j,v in s[1]:
            if j==0:d[i].append([])
            d[i][-1].append(v)
    elif m=='delta':
        for i,j,v in s[1]:
            if j<0:d[i].append(v)
            else:
                z=d[i][-1].copy();z[j]=v;d[i].append(z)
    elif m in ['fields','pair','latest']:
        d=[[v] if v else [] for v in s[1]]
    else:d=s[1]
    return d
def start(m,profiles,plans):
    return freeze([[profiles,plans], [] if m in ('log','atom','delta') else [[] for _ in plans],
                   [[] for _ in plans] if m in ['pair','fields'] else []])
def observe(m,b,i,v):
    s=json.loads(b);p=s[1]
    if m=='log':p.append([i,*v])
    elif m=='atom':p.extend([[len(p)//4,i,j,y] for j,y in enumerate(v)]) # explicit version and field
    elif m=='delta':
        d=history(m,s)[i];diff=[] if not d else [j for j in range(4) if d[-1][j]!=v[j]]
        p.append([i,diff[0],v[diff[0]]] if len(diff)==1 else [i,-1,v])
    elif m=='ordered':p[i].append(v)
    elif m=='distinct':
        if v in p[i]:p[i].remove(v)
        p[i].sort();p[i].append(v) # only the last row has temporal semantics
    else:
        p[i]=v
        if m in ['fields','pair']:
            width=1 if m=='fields' else 2
            masks=itertools.combinations(range(4),width)
            if not s[2][i]:s[2][i]=[[] for _ in itertools.combinations(range(4),width)]
            for a,J in zip(s[2][i],masks):
                key=[v[j] for j in J]
                if key not in a:a.append(key);a.sort()
    return freeze(s)
def match(m,b,cues):
    s=json.loads(b)
    if m in ['fields','pair']:
        w=1 if m=='fields' else 2
        masks=list(itertools.combinations(range(4),w))
        # For singleton in pair storage, any one projection suffices.
        return [i for i,groups in enumerate(s[2]) if all(
            any(all(j not in cues or cues[j]==x for j,x in zip(mask,u)) for u in a)
            for mask,a in zip(masks,groups) if any(j in cues for j in mask))]
    return [i for i,vs in enumerate(history(m,s)) if any(all(v[j]==x for j,x in cues.items()) for v in vs)]
def act(m,b,op):
    cues,j,x=op
    I=match(m,b,cues)
    if len(I)==1:
        i=I[0];v=history(m,json.loads(b))[i][-1].copy();v[j]=x;b=observe(m,b,i,v)
    return b,I
def linked(m,b,cues):
    # resolve an earlier description, follow plan->host->delegate alias->person->food restriction
    s=json.loads(b);people,plans=s[0];I=match(m,b,cues)
    if len(I)!=1:return None
    i=I[0];host,kind=plans[i];alias=people[host][1]
    guest=next(name for name,row in people.items() if row[0]==alias)
    return [host,kind,alias,guest,people[guest][2],history(m,s)[i][-1][1]]
# Hidden simulation independent of deployed methods. Histories assigned by seed.
VALUES=[['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],['Ash','Elm','Oak','Yew','Bay','Fir','Ivy'],
        ['8am','9am','1pm','3pm','4pm','5pm','7pm'],['open','held','cancelled','tentative']]
def make(seed,family):
    rng=random.Random(seed);dense=family=='churn'
    names=['Jo','Sam','Lee','Kai'];aliases=rng.sample(['J','S','L','K'],4)
    people={n:[aliases[i],aliases[(i+1)%4],t] for i,(n,t) in enumerate(zip(names,['no dairy','vegan','no nuts','no eggs']))}
    plans=[[n,a] for n in names for a in ['art','run']]
    D=[a[:(3 if dense else 6)] for a in VALUES]
    seq=[];truth=[[] for p in plans]
    def push(i,v):truth[i].append(v);seq.append((i,v))
    for i in range(8):push(i,[rng.choice(d) for d in D])
    for _ in range(48):
        i=rng.choices(range(8),[5,4,3,2,1,1,1,1] if dense else None)[0]
        v=truth[i][-1].copy()
        if dense and rng.random()<.25:v=rng.choice(truth[i]).copy()
        else:
            for j in rng.sample(range(4),rng.choice([1,1,2,3] if dense else [1,1,1,2])):
                v[j]=rng.choice([x for x in D[j] if x!=v[j]])
        push(i,v)
    return people,plans,seq,truth
def exact(T,q):
    return [i for i,H in enumerate(T) if any(all(v[j]==x for j,x in q.items()) for v in H)]
def probes(T):
    # exhaustive combinations seen in one version or possible by a within-plan mixed join
    out=defaultdict(list)
    for k in range(1,5):
        for mask in itertools.combinations(range(4),k):
            seen=defaultdict(set);mix=set()
            for i,H in enumerate(T):
                for v in H:seen[tuple(v[j] for j in mask)].add(i)
                mix.update(itertools.product(*(set(v[j] for v in H) for j in mask)))
            for key in sorted(mix):
                I=sorted(seen.get(key,[]));q=dict(zip(mask,key))
                tag='ghost' if not I else 'many' if len(I)>1 else 'live' if all(T[I[0]][-1][j]==x for j,x in q.items()) else 'past'
                out[k,tag].append((q,I))
    return out
def sample(T,seed):
    R=random.Random(21+seed);P=probes(T)
    return [(k,tag,q,I) for (k,tag),items in sorted(P.items()) for q,I in R.sample(items,min(4,len(items)))]
def operations(T,seed):
    # Eight *new* edits, including reversals via a former description and false leads.
    R=random.Random(seed+219)
    seq=[];T=[a[:] for a in T];old=None
    for step,k in enumerate([2,3,2,2,3,3,2,3]):
        if step in (2,5):q=old.copy()
        else:
            i=R.randrange(8);H=T[i];q={}
            for trial in range(80):
                i=R.randrange(8);H=T[i];v=R.choice(H)
                q={j:(R.choice(H) if step in (3,7) else v)[j] for j in sorted(R.sample(range(4),k))}
                I=exact(T,q)
                if (not I if step in (3,7) else len(I)==1):break
            if step in (0,4):old=q.copy()
        I=exact(T,q)
        x=['cancelled','held','open','held','tentative','cancelled','held','open'][step]
        if len(I)==1:
            v=T[I[0]][-1].copy();v[3]=x;T[I[0]].append(v)
        seq.append(((q,3,x),I,[h[-1] for h in T]))
    return seq
def simulate(family,seed):
    a,p,seq,T=make(seed,family)
    Q=sample(T,seed);E=operations(T,seed)
    cases=[];tests=[];edits=[]
    for m in METHODS:
        label=dict(family=family,seed=seed,method=m)
        t=now();b=start(m,a,p)
        for i,v in seq:b=observe(m,b,i,v)
        write=1e6*(now()-t)/len(seq)
        D=history(m,json.loads(b))
        assert all(x[-1]==y[-1] for x,y in zip(T,D))
        # An ordered retrieval must have a chronological witness. Last-only, marginals, and sets abstain.
        ordered=m in ['log','delta','ordered','atom']
        if ordered:assert D==T
        old=[x[-2]==y[-2] if ordered else False for x,y in zip(T,D) if len(x)>1]
        t=now();pred=[match(m,b,q) for k,tag,q,I in Q];lookup=1e6*(now()-t)/len(Q)
        linked_hits=[]
        for (k,tag,q,I),J in zip(Q,pred):
            if m in ('log','delta','ordered','distinct','atom') or (m=='pair' and k<=2) or (m=='fields' and k==1):
                assert I==J
            if len(I)==1:
                i=I[0];host,kind=p[i];alias=a[host][1];guest=next(n for n,row in a.items() if row[0]==alias)
                gold=[host,kind,alias,guest,a[guest][2],T[i][-1][1]]
                linked_hits.append(linked(m,b,q)==gold)
            tests.append(dict(**label,width=k,tag=tag,cues=q,truth=I,found=J,exact=int(I==J),
                              action=int((I if len(I)==1 else [])==(J if len(J)==1 else []))))
        base=b;pollution=[];actions=[]
        for l,(op,I,true_state) in enumerate(E):
            t=now();b,J=act(m,b,op);lat=1e6*(now()-t)
            state=[h[-1] for h in history(m,json.loads(b))]
            err=sum(v!=w for v,w in zip(state,true_state))
            pollution.append(err);actions.append((I if len(I)==1 else [])==(J if len(J)==1 else []))
            if m in ('log','delta','ordered','distinct','atom'):assert err==0 and I==J
            edits.append(dict(**label,step=l,op=op,truth=I,found=J,exact=int(I==J),action=int(actions[-1]),wrong_records=err,edit_us=round(lat,2),bytes_after=len(b)))
        cases.append(dict(**label,bytes=len(base),zlib=len(zlib.compress(base,9)),tokens=cost(base),
                          write_us=write,match_us=lookup,present=1,previous=avg(old),linked=avg(linked_hits),
                          exact=avg(x['exact'] for x in tests[-len(Q):]),action=avg(actions),clean=int(pollution[-1]==0),
                          pollute=avg(pollution),ever_error=int(max(pollution)>0),end_bytes=len(b)))
    return cases,tests,edits
def batch(mode):
    tag=Path('results')/mode
    tag.mkdir(exist_ok=True)
    N=12 if mode.startswith('dev') else 48
    S=900 if mode.startswith('dev') else 972100
    for j,fam in enumerate(['local','churn']):
        for l in range(0,N,12):
            f=tag/f'{fam}_{l:02}.json.gz'
            if f.exists():continue
            start_t=now()
            ds=[simulate(fam,S+100*j+i) for i in range(l,l+12)]
            dump(f,ds)
            print(mode,fam,l,len(ds),round(now()-start_t,3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    cases=[];tests=[];edits=[]
    for f in sorted(tag.glob('*.gz')):
        for a,b,c in read(f):cases.extend(a);tests.extend(b);edits.extend(c)
    table(tag/'cases.csv',cases)
    for typ,data,dims,metrics in [('overview',cases,'family method','bytes zlib tokens write_us match_us present previous linked exact action clean pollute ever_error end_bytes'),
                       ('width',tests,'family method width tag','exact action'),('updates',edits,'family method step','exact action wrong_records edit_us bytes_after')]:
        s=[dict(**dict(zip(dims.split(),k)),N=len(rows),**means(rows,metrics)) for k,rows in group(data,dims).items()]
        table(tag/(typ+'.csv'),s)
        if typ=='overview':
            for r in s:print(r['family'],r['method'],*(round(r[k],3) for k in 'bytes zlib tokens linked exact action clean'.split()))
if __name__=='__main__':assert sys.argv[1] in ['dev','dev2','eval'];batch(sys.argv[1])
