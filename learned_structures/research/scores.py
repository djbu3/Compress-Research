"""Read-only score analysis. No model modules or re-execution of rankers."""
from pathlib import Path
import gzip,json,csv,sys,statistics,collections,re
import numpy as np
D=Path('results');out=Path('tables');out.mkdir(exist_ok=True)
def read(f):return json.loads(gzip.decompress(Path(f).read_bytes()))
def rows(p):return list(csv.DictReader(open(p)))
def mean(x):
    vals=[k for k in x if k is not None and k!='']
    return statistics.fmean(vals) if vals else None
def table(n,rs):
    with open(out/(n+'.csv'),'w') as f:
        keys=list(dict.fromkeys(a for r in rs for a in r))
        w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rs)
def metrics(r):
    d=r['scores'].copy()
    for k in ('time_before','time_after','needboth','tightpair','current','historical'):
        sel=[z for z in r['items'] if z['cat']=='update']
        if k in ('current','historical'):sel=[z for z in r['items'] if z['expected'][-1][3]==int(k=='current')]
        if k in ('time_after','time_before'):sel=[z for z in sel if z['expected'][-1][3]==int(k=='time_after')]
        if k=='tightpair':d[k]=mean(r['items'][i]['tight']*r['items'][i+1]['tight'] for i in range(0,20,2));continue
        if k=='needboth':d[k]=mean(z['exact'] for z in r['items'] if z['hop']>=2);continue
        d[k]=mean(z['exact'] for z in sel)
    if 'parsed' in r['items'][0]:
        def drop(g):return [(x[0],*x[2:]) for x in g]
        d['untyped']=mean(len(z['parsed'][1])==len(z['expected']) and drop(z['got'])==drop(z['expected']) for z in r['items'])
        d['badprogram']=mean(not z['program'] and not z['exact'] for z in r['items'])
        d['badstate']=mean(z['program'] and not z['exact'] for z in r['items'])
        assert abs(d['exact']+d['badprogram']+d['badstate']-1)<1e-8
    assert d['exact']<=d['full']+1e-9
    return d
def avgdict(rr):
    return {k:mean(r.get(k) for r in rr) for k in dict.fromkeys(a for r in rr for a in r)}
def summarize(name):
    data=[];allworld=[];probes=[]
    for f in sorted((D/('final-'+name)).glob('*.gz')):
        z=read(f);m=z['key'];head=dict(method=m,case=z['case'],fit=z['seed'],lr=z['lr'])
        metrics0=[]
        for r in z['rows']:
            d=metrics(r);metrics0.append(d)
            allworld.append(dict(**head,seed=r['seed'],**d))
        for p in z['probes']:probes.append({k:v for k,v in p.items() if k!='traces'})
        data.append(dict(**head,**avgdict(metrics0)))
    if probes:table('probes',probes)
    if name=='test':
        gr=collections.defaultdict(list)
        for f in sorted((D/'raw_final').glob('*.gz')):
            z=read(f)
            for k,r in z['rows'].items():
                h=dict(method=k,case=z['case'],fit=17,lr=.012)
                d=metrics(r);gr[(k,z['case'])].append(d)
                allworld.append(dict(**h,seed=z['seed'],**d))
        for (k,c),scores in gr.items():data.append(dict(method=k,case=c,fit=17,lr=.012,**avgdict(scores)))
    table(name,data);table(name+'_world',allworld)
    return data,allworld
def paired(allworld):
    outrows=[]
    draw=np.random.default_rng(5309).integers(8,size=(10000,8))
    for seed,lr in [(17,.012),(17,.006),(53,.012),(53,.006)]:
        for case in ['test','newlex','renamed','aliases','newsyntax','filler']:
            d=collections.defaultdict(dict)
            for v in allworld:
                if (v['fit'],v['lr'],v['case'])==(seed,lr,case):d[v['method']][v['seed']]=v
            for ref in d:
                if ref=='ptrMask':continue
                assert len(d[ref])==8 and set(d[ref])==set(d['ptrMask'])
                for k in ['exact','pair','tight','full','untyped','bind','extract','recall','clean','program','mirror','hop3','b48','b80','b128','bytes','tokens','search_ms']:
                    if d[ref][9000].get(k) is None:continue
                    delta=np.array([d['ptrMask'][i][k]-d[ref][i][k] for i in range(9000,9008)])
                    lo,hi=np.percentile(delta[draw].mean(1),[2.5,97.5])
                    outrows.append(dict(method='ptrMask',ref=ref,case=case,seed=seed,lr=lr,metric=k,diff=delta.mean(),lo=lo,hi=hi,
                        festival=delta[::2].mean(),campus=delta[1::2].mean(),positive=int((delta>0).sum())))
    table('paired',outrows)
def ledger():
    records=[];results=[]
    for sweep in ['A','B','D']:
        stage='D-dev' if sweep=='D' else 'search-dev'
        for p in csv.DictReader(open('plans/'+sweep+'.tsv'),delimiter='\t'):
            k=p['endpoint'];target=float(p['delta_pp'])
            def load(key):return read(D/stage/(key+'_17_0.012.gz'))
            a=load(p['policy']);b=load(p['reference'])
            def scores(z):
                return {(r['case'],r['seed']):r['scores']['exact' if k in ('mixed','nonce') else k] for r in z['rows'] if k not in ('mixed','nonce') or r['case']==k}
            x=scores(a);y=scores(b)
            assert set(x)==set(y)
            delta=100*(mean(x.values())-mean(y.values()))
            sign=np.sign(target)
            verdict='met' if delta*sign>=abs(target)-1e-9 else 'reversed' if delta*sign<=-abs(target)+1e-9 else 'missed'
            records.append(dict(**p,init=17,lr=.012,histories='2000-2003',score=mean(x.values())*100,base=mean(y.values())*100,difference=delta,
                conclusion=verdict,warm_s=a['sec'],baseline_s=b['sec'],peak_KiB=a['rss'],scope='fit and evaluate' if a.get('fit',True) else 'evaluate existing fit',cases=','.join(sorted(set(i for i,j in x)))))
    table('ledger',records)
    Path('LEDGER.csv').write_bytes((out/'ledger.csv').read_bytes())
    for stage in ['dev','search-dev','search-rep','D-dev','contrast-dev']:
        for f in sorted((D/stage).glob('*.gz')):
            a=read(f);stats=a.get('stats',{})
            for c in sorted(set(z.get('case','') for z in a['rows'])|{'mean'}):
                r=[metrics(z) for z in a['rows'] if c=='mean' or z['case']==c]
                results.append(dict(group=stage,model=a['key'],case=c,seed=a.get('seed',17),lr=a.get('lr',.012),seconds=a['sec'],train_s=a.get('train'),parameters=sum(y['params'] for y in stats.values()) if stats else None,**avgdict(r)))
    table('screens',results)
    print('ledger',len(records),collections.Counter(z['conclusion'] for z in records))
def timing():
    jobs=[]
    for f in sorted(Path('logs').glob('*.time')):
        rec=dict(re.findall(r'(\w+)=([\d.]+)',f.read_text()))
        if 'exit' in rec:jobs.append(dict(job=f.stem,**rec))
    table('jobs',jobs)
    print('jobs',len(jobs),sum(float(r['wall']) for r in jobs),sum(float(r['sys'])+float(r['cpu']) for r in jobs),max(int(r['rss_KiB']) for r in jobs))
    group=[r for r in rows(out/'screens.csv') if r['case']=='mean' and r['group'] in ('search-dev','D-dev','search-rep')]
    for stage in set(z['group'] for z in group):
        a=[float(r['seconds']) for r in group if r['group']==stage]
        print(stage,len(a),statistics.median(a),max(a))
def natural():
    result=[]
    for f in sorted((D/'final-few').glob('*.gz')):
        d=read(f);r=d['natural']['summary'];p=r['accuracy'];ci=r['difference']
        result.append(dict(method=d['key'],seed=d['seed'],lr=d['lr'],n=r['n'],accuracy=p['mean'],lo=p['lo'],hi=p['hi'],invalid=r['invalid'],max_if_fixed=p['mean']+r['invalid'],typed=r['typed'],both=r['both'],first=r['by_child_first']['1'],second=r['by_child_first']['0'],**r['by_pid'],difference=ci['mean'],dlow=ci['lo'],dhigh=ci['hi'],ms=r['ms'] if d['key'] not in ('first','cue') else None))
    table('natural',result)
if __name__=='__main__':
    ledger();timing();natural();summarize('axes')
    data,worlds=summarize('test');paired(worlds)
    for a in data:
        if a['fit']==17 and a['lr']==.012 and a['method'] in ['ptrMask','ptrClosedMask','near','ptrKeyRule','ptrRandom','ce','hand','cnn']:
            print(a['method'],a['case'],*[round(100*a[x],2) for x in ['exact','pair','tight','full']])
