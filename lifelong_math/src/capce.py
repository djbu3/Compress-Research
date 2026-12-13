from replay import *
from policies import flatten,shortlist
def endpoints_ce(h):
    for a in ('event','atom','raw'):
        for c in CAPS:
            for p in ['density','diverse']+(['neighbor','prefix','signed'] if a=='event' else []):
                tr=construct(h,a,c,p,0)
                yield f'{a}-{p}-{c}',view(h,a,p,tr),tr[-1]
    for a in ('B1p_B','B1_B','JG_B'):
        s=state(h,a);yield a,s,s
def getold(h):
    cache={};old=np.load(D/'emb/test'/h/'ext.npz')
    for a in ('event_all','atom_all','raw','JG_F','B1_F'):
        x=state(h,a)['records']
        for k in ('one','pair'):
            strings=x if k=='one' else [spans.visible(x,g,'pair') for g in spans.groups(x,'pair')]
            scores=old[a+'__'+k]
            for j,y in enumerate(scores):
                for i in np.where(y>-1e3)[0]:cache[j,strings[i]]=float(y[i])
    return cache
def batch(x,q):
    for kind in ('one','pair'):
        g=[(j,) for j in range(len(x))] if kind=='one' else spans.groups(x,'pair')
        texts=['\n'.join(x[i] for i in b) for b in g]
        lex=spans.lexical(spans.invindex(texts),q)
        yield kind,g,texts,lex,spans.order(lex)[:,:32]
def feature(h):
    q=qs(h);old=getold(h);fresh={};reps=0;reused=0;ss={}
    for name,s,meta in endpoints_ce(h):
        x=s['records'];ss[name]=x
        for k,g,v,lex,z in batch(x,q):
            for j,row in enumerate(z):
                for i in row:
                    key=j,v[i];reps+=1
                    if key in old:reused+=1
                    else:fresh.setdefault(key,len(fresh))
    obj=dict(h=h,q=q,arms=ss,missing=list(fresh),n=reps,reused=reused)
    dumpgz(f'ce/jobs/{h}.gz',[obj]);log(h,len(fresh),reps,reused)
def evaluate(h):
    from tokenizers import Tokenizer
    job=gzrows(f'ce/jobs/{h}.gz')[0];q=job['q'];t=np.load(f'ce/score/{h}.npz');cost={}
    assert str(t['sha'])==sha(Path(f'ce/jobs/{h}.gz').read_bytes()) and len(t['y'])==len(job['missing'])
    scores=getold(h)
    scores.update({tuple(k):float(v) for k,v in zip(job['missing'],t['y'])})
    with gzip.open(f'ce/score/{h}.json.gz','rt') as f:stats=json.load(f)
    assert stats['sha']==str(t['sha']);cost=stats['count']
    data=[];timed=[]
    for name,s,meta in endpoints_ce(h):
        x=s['records'];assert job['arms'][name]==x
        review=reviewed(s);prices=np.array([memory.tokens(t+'\n') for t in x])
        for k,g,v,lex,z in batch(x,q):
            y=np.full_like(lex,-1e4)
            for j,row in enumerate(z):y[j,row]=[scores[j,v[i]] for i in row]
            order=flatten(spans.order(shortlist(y,z,lex)),g,len(x))
            answers=judge.answers(review,order,prices)
            dst=Path('audit/ce',h,name+'-'+k+'.gz')
            dumpgz(dst,([*rec,order[rec[0],:max(rec[6])].tolist()] for rec in answers))
            for kind in ['positive','negative']:
                a=[u for u in answers if u[1]==kind]
                final=np.array([[j=='E' for j in u[4]] for u in a])
                data.append(dict(h=h,name=name,unit=k,kind=kind,n=len(a),tokens=meta['tokens'],body=meta['text_bytes'],key=0,deploy=meta['text_bytes'],ce=z.shape[1],ce_tokens=cost[name+'_'+k],frac256=pct([u[5][7] for u in a]),**dict(zip(CUTS,100*final.mean(0)))))
            for r in stats['live'][name+'_'+k]:
                assert set(r['first'])<=set(range(len(x)))
                initial=order[r['q'],:len(r['first'])].tolist()
                timed.append(dict(h=h,name=name,unit=k,match=int(initial==r['first']),**{a:b for a,b in r.items() if a!='first'}))
    table(f'tables/capce/{h}.csv',data);table(f'tables/capce/live{h}.csv',timed);log(h,len(data))
def merge():
    records=sum([readcsv(f'tables/capce/{h}.csv') for h in TEST],[])
    live=sum([readcsv(f'tables/capce/live{h}.csv') for h in TEST],[]);tab=[]
    for (name,unit,kind),d in group(records,'name unit kind').items():
        w=[r for r in live if r['name']==name and r['unit']==unit]
        times=np.array([float(r['ms']) for r in w])
        tab.append(dict(name=name,unit=unit,kind=kind,median=np.median(times),p95=np.percentile(times,95),load=np.mean([float(r['load_ms']) for r in w]),match=pct([int(r['match']) for r in w]),**{k:np.mean([float(r[k]) for r in d]) for k in list(d[0])[5:]}))
    table('tables/capce.csv',tab)
if __name__=='__main__':
    for h in TEST:
        if sys.argv[1]=='prepare':
            if not Path(f'ce/jobs/{h}.gz').exists():feature(h)
        elif sys.argv[1]=='eval':evaluate(h)
    if sys.argv[1]=='eval':merge()
