"""Fresh random priorities share the exact pricing rule, use no verification."""
from views import *
from preserve import price
from evaluate import grade
from codec import snapshot_bytes
def build(sessions,h,seed):
    k=f'R{seed}-50';p=Path(f'traces/{h}/{k}.jsonl.gz')
    if p.exists():return
    state='';tr=[]
    for s in sessions:
        t=now();a=s['raw'];allow=memory.tokens(memory.pack(s['event']))//2
        score=lambda i:int(sha(f'rand{seed}/'+a[i])[:10],16)/2**40/math.sqrt(price(a[i])+8)
        spend=0;keep=[]
        for i in sorted(range(len(a)),key=lambda j:(-score(j),j)):
            if spend+price(a[i])<=allow:
                spend+=price(a[i]);keep.append(i)
        delta=memory.pack(s['event']+[a[i] for i in sorted(keep)])
        nxt=state+delta
        ms=(now()-t)*1000
        tr.append(dict(h=h,name=k,t=s['session'],prior=sha(state),sha=sha(nxt),delta=delta,selected=sorted(keep),allowance=allow,spent=spend,ms=ms,tokens=memory.tokens(nxt),body=len(nxt.encode()),verify=0,verify_tokens=0))
        state=nxt
    tr[-1]['packed']=len(snapshot_bytes(state))
    gzsave(p,tr)
def run():
    data=read('data/real.json');out=[]
    for h in TEST:
        sessions=[t for t in data if t['id'].split('-')[0]==h]
        for seed in range(91,107):
            build(sessions,h,seed)
            k=f'R{seed}-50'
            if seed==91:assert records(h,k)==records(h,'shuffle-50')
            out.append(grade(h,k,'dense')[0])
        log(h,len(out))
    table('tables/random.csv',out)
    for k in ['tokens','full','b256']:
        v=[avg(g,k) for g in group(out,'method').values()]
        print(k,'mean/std/min/max',np.mean(v),np.std(v,ddof=1),min(v),max(v))
if __name__=='__main__':run()
