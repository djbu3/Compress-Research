"""Exact offline evaluation. The only deployable functions live in order.py."""
from pathlib import Path
import sys,os,csv,itertools,json,time
from order import round_robin,deploy
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
os.environ.setdefault('LME_CACHE',str(ROOT/'frozen'))
from analytic import classified,marks,load
from pointwise_score import solve,cdf,CUTS
from rank import K,B
import numpy as np
FOLDER=ROOT/'extra_order'
def save(name,rows):
    with (FOLDER/(name+'.csv')).open('w') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
        for row in rows:w.writerow({k:round(float(v),12) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

def prefix(order,req,cost):
    if not set(req)<=set(order):return np.zeros(len(CUTS))
    k=max(order.index(i) for i in req)+1
    c=sum(cost[i] for i in order[:k])
    return np.array([1]+[int(k<=b) for b in K]+[int(c<=b) for b in B],float)

def test():
    from live import pack_group
    from stream import length,TOKENIZER,Tokenizer,serial
    tok=Tokenizer.from_file(str(TOKENIZER))
    rows=[['2024/01/31 user| melon\n','2024/01/31 assistant| melon pie\n'],['2024/01/31 user| pie\n','2024/01/31 assistant| apples\n']]
    for selection in [(0,1),(1,),(0,),()]:
        payload=b''.join(pack_group(rows[k],True) for k in selection)
        orig=b''.join(serial(t) for k in selection for t in rows[k])
        assert len(orig)==len(payload) and length(tok,orig.decode())==length(tok,payload.decode())
        a,b=deploy(payload,'melon')
        assert sorted(a)==sorted(b)==sorted(t for k in selection for t in rows[k])
        if len(selection)==2:assert b==[rows[0][0],rows[1][0],rows[0][1],rows[1][1]]
    rng=np.random.default_rng(56217)
    for _ in range(100):
        n=int(rng.integers(2,10))
        sessions=sorted(rng.integers(0,5,n).tolist())
        order=rng.permutation(n).tolist()
        custo=rng.integers(1,300,n).tolist()
        req=rng.choice(n,size=int(rng.integers(1,min(3,n)+1)),replace=False).tolist()
        first={sessions[i]:i for i in reversed(order)}
        leading=all(first[sessions[i]]==i for i in req)
        diverse=round_robin(order,sessions);groups=sorted(set(sessions))
        rights=[];lefts=[]
        for mask in itertools.product([False,True],repeat=len(groups)):
            keep={g for g,y in zip(groups,mask) if y}
            plain=[i for i in order if sessions[i] in keep]
            ifound=round_robin(plain,sessions)
            assert ifound==[i for i in diverse if sessions[i] in keep]
            plain_value=prefix(plain,req,custo);new_value=prefix(ifound,req,custo)
            if leading:assert np.all(new_value>=plain_value)
            rights.append(new_value);lefts.append(plain_value)
        for kind,actual in [(diverse,rights),(order,lefts)]:
            _,pred=solve(kind,req,sessions,custo)
            assert np.allclose(np.mean(actual,axis=0),pred['shared'],atol=1e-10)
    # Losing and gaining examples for rank-two targets.
    assert round_robin([0,1,2],[0,0,1])==[0,2,1]
    assert round_robin([0,1,2,3,4],[0,1,1,1,0])==[0,1,2,4,3]
    print('Passed 100 exhaustive instances, tie and payload checks and both signs for depth two')

def main():
    test()
    paired={}
    with open('runs/pointwise_risks.csv') as stream:
        for row in csv.DictReader(stream):
            if row['scorer']=='pointwise':
                paired.setdefault(int(row['case']),{})[row['cut']]=(float(row['independent']),float(row['shared']))
    rows=[];rerank_time=[]
    for j,labels,x,status in classified('test'):
        if status!='eligible':continue
        sh=load('runs/shape/%d.json'%j);order=load('runs/pointwise/%d.json'%j)
        sessions=np.repeat(np.arange(len(sh['blocks'])),sh['blocks']).tolist()
        cost=sh['length']
        stamp=time.perf_counter_ns()
        new=round_robin(order,sessions)
        rerank_time.append(time.perf_counter_ns()-stamp)
        # Offline only below this line
        off=np.cumsum([0]+sh['blocks'])
        req=[int(off[s])+t for s,t in marks(labels,x['order'])[0]]
        leaders={sessions[i]:i for i in reversed(order)}
        leading=all(leaders[sessions[i]]==i for i in req)
        old_meta,old=solve(order,req,sessions,cost)
        new_meta,newer=solve(new,req,sessions,cost)
        assert old_meta['r']==new_meta['r'] and old_meta['d']==new_meta['d']
        if leading:assert old_meta['r']==old_meta['d']
        for p in [.5,1.]:
            if p==1:
                iid=plain=prefix(order,req,cost);changed=prefix(new,req,cost)
            else:iid,plain,changed=old['independent'],old['shared'],newer['shared']
            if leading:assert (changed+1e-12>=plain).all()
            for t,key in enumerate(CUTS):
                if p==.5:assert np.allclose([iid[t],plain[t]],paired[j][key],atol=1e-9)
                rows.append(dict(case=j,p=p,cut=key,r=len(req),d=old_meta['d'],leading=int(leading),
                    iid=iid[t],shared=plain[t],diverse=changed[t],order_gain=changed[t]-plain[t],
                    diverse_iid=changed[t]-iid[t],shared_iid=plain[t]-iid[t]))
    save('cases',rows)
    print('Median diversity-only reorder, microseconds',np.median(rerank_time)/1000)
    summary=[];rng=np.random.default_rng(3721)
    for p in [.5,1.]:
        for key in CUTS:
            subset=[r for r in rows if r['cut']==key and r['p']==p]
            assert len(subset)==420
            for tag,cases in [('all',subset),('leading',[r for r in subset if r['leading']]),
                ('other',[r for r in subset if not r['leading']]),
                ('leading_single',[r for r in subset if r['leading'] and r['r']==1]),
                ('other_single',[r for r in subset if not r['leading'] and r['r']==1]),
                ('r>d',[r for r in subset if r['r']>r['d']])]:
                n=len(cases)
                dims=['iid','shared','diverse','order_gain','diverse_iid','shared_iid']
                z=np.array([[r[k] for k in dims] for r in cases])
                weights=rng.multinomial(n,[1/n]*n,size=4000)/n
                low,high=np.quantile(weights@z[:,3:],[.025,.975],axis=0)
                res=dict(p=p,cut=key,stratum=tag,n=n,**dict(zip(dims,z.mean(axis=0))))
                for i,k in enumerate(dims[3:]):
                    res[k+'_lo']=low[i];res[k+'_hi']=high[i]
                res['wins']=int((z[:,3]>1e-10).sum());res['losses']=int((z[:,3]<-1e-10).sum())
                summary.append(res)
                if key in ('t256','k5') and tag in ('all','leading','other'):
                    print(p,key,tag,n,*[round(float(v)*100,3) for v in [*z.mean(axis=0),low[0],high[0],low[1],high[1]]])
    save('summary',summary)
if __name__=='__main__':main()
