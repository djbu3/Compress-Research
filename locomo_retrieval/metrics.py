"""Summaries from frozen labels. Always pair endpoints on the same conversations."""
from evaluate import *
from statistics import mean
from itertools import combinations
SPLIT=read('assets/split_manifest.json')
MAIN=SPLIT['eval']
def pc(x,y):return 100*x/y if y else None
def counts(data):
    n=len(data)
    for t,m in enumerate(METRICS):
        ok=sum(q['status'][t]=='E' for q in data)
        conflict=sum(q['status'][t]=='C' for q in data)
        stored=sum(q['status'][0]=='E' for q in data)
        pos=sum(q['positive'][t]=='1' for q in data)
        lost=sum(q['status'][0]=='E' and q['status'][t]!='E' for q in data)
        rescued=sum(q['status'][0]!='E' and q['status'][t]=='E' for q in data)
        frac=sum(q['fraction'][t] for q in data)
        assert ok==stored-lost+rescued
        missed=sum(q['status'][0]=='M' and q['status'][t]!='E' for q in data)
        distorted=sum(q['status'][0]=='C' and q['status'][t]!='E' for q in data)
        assert n==ok+lost+missed+distorted
        costs=[q['k_tokens'][t-1] if t<=5 else q['b_tokens'][t-6] for q in data] if t else []
        num=[q['b_counts'][t-6] for q in data] if t>5 else []
        yield dict(cut=m,n=n,complete=ok,rate=pc(ok,n),sum_fraction=frac,fractional=pc(frac,n),
                   conflict=conflict,positive=pos,positive_rate=pc(pos,n),missing=missed,distorted=distorted,retrieval_loss=lost,
                   rescued=rescued,stored=stored,conditional=pc(stored-lost,stored),mean_tokens=mean(costs) if costs else None,
                   mean_k=mean(num) if num else None)
def grouped(data,keys):
    d=collections.defaultdict(list)
    for r in data:d[tuple(r[k] for k in keys)].append(r)
    return [(dict(zip(keys,a)),v) for a,v in sorted(d.items())]
def avg(g,k):
    a=[r[k] for r in g if r[k] is not None]
    return mean(a) if a else None
def boot(v):
    if len(v)<2:return None,None
    sides=np.random.default_rng(17).choice(v,(2000,len(v))).mean(1)
    return tuple(np.quantile(sides,[.025,.975]))
def pool(data):
    keys=['cohort','arm','kind','category','cut']
    for by,g in grouped(data,keys):
        v={k:sum(r[k] for r in g) for k in 'n complete conflict positive missing distorted retrieval_loss rescued stored sum_fraction'.split()}
        averages={k:avg(g,k) for k in 'rate fractional positive_rate conditional mean_tokens mean_k'.split()}
        ci=boot([r['rate'] for r in g if r['n']])
        yield dict(**by,conversations=sum(bool(r['n']) for r in g),**v,**averages,micro=pc(v['complete'],v['n']),
                   micro_conditional=pc(v['stored']-v['retrieval_loss'],v['stored']),lo=ci[0],hi=ci[1])
def quantify_history(qs,prior,k):
    now={q['q']:q['status'][0]=='E' for q in qs if q['kind']=='positive'}
    new=[q for q in qs if q['kind']=='positive' and q['first']==k]
    assert set(prior)<=set(now)
    return dict(eligible=len(now),complete=sum(now.values()),new_n=len(new),acquired=sum(q['status'][0]=='E' for q in new),
        prior_n=sum(prior.values()),surviving=sum(v and now[i] for i,v in prior.items()),
        prior_missing=len(prior)-sum(prior.values()),became_complete=sum(not v and now[i] for i,v in prior.items())),now
def summaries(mode,convs,dest=None):
    dest=Path(dest or ('tables/'+mode));dest.mkdir(exist_ok=True,parents=True)
    individual=[];session=[];questions=[];hist=[];stages=[];matched=[]
    for c in convs:
        prior={};raw_by_session={}
        ref=read('audit/sets/'+c+'.json')['panel']
        for s in rows(c,mode):
            run,arm,step=s['key'].split('/');k=s['session'];qs=s['results']
            head=dict(conv=c,run=run,arm=arm,session=k,key=s['key'],endpoint=s['endpoint'])
            if mode=='auto':
                if run not in ('paired','policy'):
                    uid=run,arm
                    h,prior[uid]=quantify_history(qs,prior.get(uid,{}),k)
                    hist.append(dict(**head,**h))
                for info in counts([q for q in qs if q['kind']=='positive']):session.append(dict(**head,**info))
            if run=='raw':raw_by_session[k]=qs
            relevant=[]
            if run=='raw':
                if s['endpoint']:
                    relevant.append('comparison' if c in MAIN else 'dev' if c!='conv-41' else 'raw41')
                if k==3 and c not in MAIN:
                    relevant+=['replay','policies']
                    if c=='conv-41':relevant+=['pilot','failed']
            elif s['endpoint']:
                if run=='eval': relevant.append('comparison')
                elif run=='paired':relevant.append('replay')
                elif run=='policy':relevant.append('policies')
                else:relevant.append(run)
            if k==3 and c in SPLIT['dev'] and run in ('dev','pilot') and arm=='JS_B':relevant.append('replay')
            if not relevant:continue
            if s['endpoint'] or run=='raw' or mode=='review':
                for q in qs:
                    info=dict(**head,qid=q['q'],question=ref[q['q']]['benchmark']['question'],kind=q['kind'],category=q['category'],
                        paths=json.dumps(q['routes']),witness_first_rank=json.dumps(q['start']),positive_mask=q['positive'],conflict_mask=q['conflict'])
                    for j,m in enumerate(METRICS):
                        info[m]=q['status'][j];info[m+'_fraction']=q['fraction'][j]
                    questions.append(info)
            for cohort in relevant:
                for kind in ('positive','negative'):
                    for cat in (['all','1','2','3','4'] if kind=='positive' else ['all']):
                        filtered=[q for q in qs if q['kind']==kind and (cat=='all' or str(q['category'])==cat)]
                        for info in counts(filtered):individual.append(dict(**head,cohort=cohort,kind=kind,category=cat,**info))
    agg=list(pool(individual))
    table(dest/'by_conversation.csv',individual);table(dest/'aggregate.csv',agg)
    table(dest/'questions.csv',questions)
    primary=[x for x in agg if x['cohort']=='comparison' and x['kind']=='positive' and x['category']=='all']
    table(dest/'main.csv',primary)
    pairs=[]
    for by,g in grouped([r for r in individual if r['cohort']=='comparison' and r['kind']=='positive' and r['category']=='all'],['cut']):
        match={(r['arm'],r['conv']):r for r in g}
        for a,b in combinations(sorted({r['arm'] for r in g}),2):
            for metric in ['rate','fractional']:
                d={c:match[a,c][metric]-match[b,c][metric] for c in convs if (a,c) in match and (b,c) in match}
                ci=boot(list(d.values()))
                pairs.append(dict(**by,left=a,right=b,metric=metric,mean=mean(d.values()),lo=ci[0],hi=ci[1],**d))
    table(dest/'paired.csv',pairs)
    if hist:
        table(dest/'session.csv',session);table(dest/'history.csv',hist)
        for by,g in grouped(hist,['run','arm','conv']):
            sums={k:sum(x[k] for x in g) for k in ['eligible','complete','new_n','acquired','prior_n','surviving','prior_missing','became_complete']}
            stages.append(dict(**by,updates=len(g),**sums,retention=pc(sums['surviving'],sums['prior_n']),
                acquisition=pc(sums['acquired'],sums['new_n']),late_recovery=pc(sums['became_complete'],sums['prior_missing'])))
        table(dest/'historical_by_conversation.csv',stages)
        final=[]
        for by,g in grouped(stages,['run','arm']):
            if by['run']=='raw':g=[r for r in g if r['conv'] in MAIN]
            sums={k:sum(r[k] for r in g) for k in ['updates','new_n','acquired','prior_n','surviving','prior_missing','became_complete']}
            final.append(dict(**by,**sums,retention=avg(g,'retention'),acquisition=avg(g,'acquisition'),retention_n=sum(r['retention'] is not None for r in g)))
        table(dest/'historical_summary.csv',final)
    for by,g in grouped(primary,['arm']):
        print(by['arm'],g[0]['n'],' '.join(f"{r['cut']} {r['rate']:.2f}" for r in g))
if __name__=='__main__':
    mode=sys.argv[1];summaries(mode,sys.argv[2:] or (MAIN if mode!='auto' else SPLIT['dev']+MAIN))
