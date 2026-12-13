"""Fixed-subset, no-deployment diagnostics. Run from the parent via ./run synthetic/natural.py."""
from envstudy import *
import itertools
F=Path('synthetic/results/natural')
I,J=np.triu_indices(32,1)
# Local bit positions 0..31 denote residents, 32..63 denote counterfactual additions.
BITS=np.left_shift(np.uint64(1),np.arange(64,dtype='u8'))
STATES=np.zeros(1+32+len(I),dtype='u8')+np.uint64((1<<32)-1)
STATES[1:33]|=BITS[32:]
STATES[33:]|=BITS[32+I]|BITS[32+J]
METHODS=['price','positive','rank','conflict_fallback']

def binary(issued,groups):
    ok=np.zeros(issued.shape,bool)
    for g in groups:ok|=(issued&g)==g
    return ok

def tests():
    # Adding x hides a later toxic record, adding y closes the final premise.
    # With prefix 2 on order x,y,toxic and S={toxic}, a naive max-of-actual-singles bound is zero.
    issued=np.array([4,5,6,3],dtype='u8')
    good=binary(issued,[2]);ok=good & ~binary(issued,[4])
    assert ok.tolist()==[False,False,False,True] and good[2]
    assert binary(np.array([1,2,3],dtype='u8'),[3]).tolist()==[False,False,True]
    assert len(set(STATES.tolist()))==529
    assert all(int(s).bit_count()==34 for s in STATES[33:])
    print('synthetic contradiction and joint-witness saturation checks passed')

def witness(q,sub):
    qid,kind,cat,first,paths,atoms=q
    groups={}
    universe=0;conflict=False
    for k,(positive,negative) in atoms.items():
        active=[]
        for groupset in (positive,negative):
            keep=[]
            for g in groupset:
                if all(j in sub for j in g):
                    mask=sum((1<<sub[j]) for j in set(g));keep.append(np.uint64(mask))
            active.append(keep)
        groups[k]=active
        for m in active[0]:universe|=int(m)
        conflict|=len(active[1])>0
    occupied=((BITS[32:]&np.uint64(universe))!=0)
    return paths,groups,occupied,conflict

def classify(paths,groups,issued):
    yes=np.zeros(len(issued),bool);support=yes.copy()
    for path in paths:
        pos=np.ones_like(yes);neg=np.zeros_like(yes)
        for k in path:
            if not groups[k][0]:
                pos[:]=False;break
            pos&=binary(issued,groups[k][0])
            neg|=binary(issued,groups[k][1])
        support|=pos;yes|=pos&~neg
    return yes,support

def indices(h,arm,style,n):
    assert n>=64
    z=sorted(range(n),key=lambda i:sha('701/'+h+'/'+arm+'/'+str(i)))
    left=sorted(z[32:])
    mid=len(left)//2
    return z[:32]+(left[mid-16:mid+16] if style=='block' else z[32:64])

def check(h,arm,style,x,info,scores):
    ids=indices(h,arm,style,len(x))
    sub={s:i for i,s in enumerate(ids)}
    charge=np.array([memory.tokens(x[i]+'\n') for i in ids],dtype=np.int32)
    fee=charge[32:].astype(float);pairfee=fee[I]+fee[J]
    size=len(info)
    out=[];traces=[]
    fixed_order=[np.lexsort((np.array(ids),-scores[j,ids])) for j,*_ in info]
    case=[witness(q,sub) for q in info]
    for label,amount in [('full',None),('k5',5),('b128',128),('b256',256)]:
        t0=now()
        actual=np.zeros((size,len(STATES)),bool)
        loose=np.zeros_like(actual)
        bounds={k:np.zeros((size,len(I)),bool) for k in METHODS}
        hasconflict=np.zeros(size,bool)
        unit=np.ones_like(charge) if label=='k5' else charge
        maybe=np.ones(len(I),bool) if amount is None else ((unit[32+I]+unit[32+J])<=amount)
        hits=[];naive_bad=0;valid=[0,0,0]
        for row,(source,rank,wi) in enumerate(zip(info,fixed_order,case)):
            paths,groups,relevant,conflict=wi
            hasconflict[row]=conflict
            if not any(all(groups[k][0] for k in route) for route in paths):continue
            if label=='full':
                emitted=STATES;both=maybe
            else:
                orderbit=BITS[rank]
                mask=(STATES[:,None]&orderbit[None,:])!=0
                total=np.cumsum(mask*unit[rank][None,:],axis=1,dtype=np.int32)
                emitted=np.bitwise_or.reduce(((total<=amount)&mask)*orderbit[None,:],axis=1)
                order=rank.argsort()
                cost_so_far=(unit[rank]*(rank<32)).cumsum()
                both=cost_so_far[np.maximum(order[32+I],order[32+J])]+unit[32+I]+unit[32+J]<=amount
                assert np.array_equal(both,(emitted[33:]&(BITS[32+I]|BITS[32+J]))==(BITS[32+I]|BITS[32+J]))
            if row<2:
                for xx in [0,5,80,111,528]:
                    sequence=[i for i in rank if STATES[xx]&BITS[i]]
                    used=0;got=[]
                    for k in sequence:
                        if amount is not None and used+unit[k]>amount:break
                        used+=unit[k];got.append(k)
                    assert set(got)==set(np.flatnonzero(emitted[xx]&BITS))
            truth,yes=classify(paths,groups,emitted)
            actual[row]=truth;loose[row]=yes
            single=yes[1:33];pair=truth[33:]
            any_single=single[I]|single[J]
            exposed=relevant[I]&relevant[J]
            bounds['price'][row]=any_single|maybe
            bounds['positive'][row]=any_single|(exposed&maybe)
            bounds['rank'][row]=any_single|(exposed&both)
            bounds['conflict_fallback'][row]=bounds['rank'][row]|conflict
            raw=truth[1:33]
            naive_bad+=int(np.sum(pair&~(raw[I]|raw[J]|(exposed&both))))
            valid[0]+=int(pair.sum());valid[1]+=int(np.sum(pair&~any_single));valid[2]+=1
            for k in METHODS:assert not np.any(pair&~bounds[k][row])
        vals=actual.mean(0);base=vals[0];sg=(vals[1:33]-base)/fee
        incumbent=max(0.,float(sg.max()))
        density=(vals[33:]-base)/pairfee
        best=max(incumbent,float(density.max()))
        outrow=dict(h=h,arm=arm,selection=style,cut=label,questions=size,pair_actions=len(I),
                    tests=size*len(I),positive_pair_cases=valid[0],both_indispensable=valid[1],
                    attainable=valid[2],any_conflict=int(hasconflict.sum()),naive_broken=naive_bad,
                    zero_incumbent=int(incumbent==0),strict_pair_improvement=int(best>incumbent+1e-10))
        for m,b in bounds.items():
            assert not np.any(actual[:,33:]&~b)
            ub=(b.mean(0)-base)/pairfee
            assert np.all(density<=ub+1e-10)
            keep=ub>=incumbent-1e-12
            pruned_best=max(incumbent,float(density[keep].max(initial=-np.inf)))
            assert abs(pruned_best-best)<1e-10
            outrow[m]=int((~keep).sum())
        assert outrow['rank']>=outrow['positive']>=outrow['price']
        assert outrow['rank']>=outrow['conflict_fallback']
        outrow['wall_s']=now()-t0
        out.append(outrow)
    return out

def run(split):
    t0=now();tests();F.mkdir(parents=True,exist_ok=True)
    rows=[];hs=['26'] if split=='pilot' else TEST
    digest=sha(Path(__file__).read_bytes()+Path('synthetic/NATURAL-LOCK.md').read_bytes())
    for h in hs:
        file=F/(h+'.json')
        if file.exists():
            v=read(file);assert v['hash']==digest;rows+=v['data'];continue
        src='dev' if h=='26' else 'test';p=D/'emb'/src/h
        assert read(p/'mini.json')['digest']==sha((D/'jobs'/src/(h+'.json')).read_bytes())
        obs=dict(np.load(p/'mini.npz'))
        out=[]
        for arm in ['raw','event','atom']:
            s=endpoints(h,arm);info=[c for c in reviewed(s) if c[1]=='positive']
            name=arm if arm=='raw' else arm+'_all'
            assert read(D/'jobs'/src/(h+'.json'))['arms'][name]['records']==s['records']
            score=obs['Q']@obs[name+'__one'].astype('f').T
            for style in ['block','scatter']:out.extend(check(h,arm,style,s['records'],info,score))
        rows+=out;emit(file,dict(hash=digest,data=out))
        log(h,len(out),'elapsed',now()-t0)
    table(F/(split+'_scenarios.csv'),rows)
    summary=[]
    for keys in ['', 'arm','selection','cut','arm cut']:
        for v,g in group(rows,keys).items():
            total=lambda x:sum(s[x] for s in g)
            summary.append(dict(level=keys or 'all',setting=' '.join(v) or 'all',n=len(g),
              **{k:total(k) for k in ['questions','tests','pair_actions','positive_pair_cases','both_indispensable','any_conflict','naive_broken','zero_incumbent','strict_pair_improvement']},
              **{k:100*total(k)/total('pair_actions') for k in METHODS}))
    table(F/(split+'_summary.csv'),summary)
    print('version',digest,'elapsed',now()-t0)
if __name__=='__main__':run(sys.argv[1])
