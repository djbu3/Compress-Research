"""One locked pass, one file per method/block. No partial inspection needed for retries."""
from search import *
import neural.adapter as learner
from packing import codecs_impl as C
from order.pairs import trial as mirror
from neural import study
import re,os
def names():
    typed='nn linear joint phrase deep hard hidden marginal schema grammar'.split()
    policies=['posterior:'+k for k in ['hidden-bits','hidden-blind','hidden-list','hidden-exact','hidden-guard','linear-list','linear-greedy','linear-exact','linear-mass']]
    text='random lookup bm25 content stem bigram pair tfidf mmr_0.5 ppr prf_5_0.2 neighbor_2 cover knap bridge:capital bridge:outside route:hops route:clock route:defer route:swap'.split()
    return [*text,*policies]+['net:'+k for k in typed]+['pack:'+k for k in 'typed typedday event split column'.split()]+['base:raw','base:latest','mirror']
def packed(mode,histories):
    rows=[]
    for seed,h in histories:
        sessions,g=inputs(seed,h)
        cv='column' if mode=='column' else 'table';state=b'';steps=[];write=0.
        store.count.cache_clear()
        for s in sessions:
            incoming=list(map(world.render,s));t=now();state=C.update(cv,state,incoming);write+=now()-t
            steps.append([len(state),store.count(store.plain(state)),sha(state)])
        t=now();facts=C.recover(cv,state);ld=now()-t
        assert facts==list(dict.fromkeys(chain.from_iterable(sessions)))
        t=now();access=C.Access(mode,facts);index=now()-t
        by={f:{i} for i,d in enumerate(access.docs) for f in C.interpret(mode,d)}
        assert set(by)==set(facts)
        kept=[];elapsed=0
        for i,(q,cat,paths,_) in enumerate(g):
            t=now();order=access.rank(q);elapsed+=now()-t
            z=grade(order,paths,by,access.cost)
            price,_=reference(by,paths,access.cost)
            n=int(np.searchsorted(np.cumsum(access.cost[order]),80,side='right'))
            txt=''.join(access.docs[j] for j in order[:n])
            assert store.count(txt)==z['spent']
            seen=set(C.interpret(mode,txt))
            assert z['b80']==any(set(p)<=seen for p in paths)
            z.update(i=i,cat=cat,oracle=int(price<=80),floor=price,top=list(map(int,order[:20])))
            kept.append(z)
        d=dict(seed=seed,family=h,tokens=steps[-1][1],bytes=len(state),utf8=len(store.plain(state).encode()),steps=steps,pres=1.,
               write=1000*write,load=1000*ld,index=index*1000,search=elapsed*1000/len(g),items=kept)
        for k in ('full','k1','k3','k5','k10','k20','b48','b80','b128','b256','frac','oracle','spent'):
            d[k]=np.mean([u[k] for u in kept])
        for cat in CATS:d[cat]=np.mean([u['b80'] for u in kept if u['cat']==cat])
        rows.append(d)
    return dict(rows=rows,mean=summary(rows))
def invoke(key,histories):
    if key=='mirror':
        nets={k:learner.load(k) for k in ['linear','hidden','phrase','deep']}
        return dict(rows=[u for seed,h in histories for u in mirror(seed,h,False,nets)])
    a,_,b=key.partition(':')
    if a=='net':return learner.evaluate(b,learner.load(b),histories)
    if a=='base':return run(histories,b,'bm25')
    if a=='pack':return packed(b,histories)
    m=importlib.import_module(a) if b else None
    prep=(lambda I:m.prepare(b,I)) if m is not None else None
    return run(histories,'atomic',key,engine=engine,prepare=prep)
def grade_all(stage):
    hidden=stage=='--final'
    assert stage in ('--final','--smoke')
    folder=Path('scores/hidden' if hidden else 'scores/debugfinal')
    folder.mkdir(exist_ok=True,parents=True)
    sig=sha(b''.join(p.read_bytes() for p in sorted([*Path('.').glob('*.py'),*Path('neural').glob('*.py'),Path('packing/codecs_impl.py'),Path('order/pairs.py'),Path('neural/weights.sha256'),Path('FINAL-LOCK.md'),Path('PROTOCOL.md')])))
    if hidden:
        assert Path('data/pass.json').exists() and read('data/pass.json')['sig']==sig
        if (folder/'DONE').exists():raise SystemExit('final already sealed')
        if (folder/'lock.json').exists():assert read(folder/'lock.json')['sig']==sig
        else:dump(folder/'lock.json',dict(sig=sig,rev=stamp(),methods=names()))
    for p in range(6 if hidden else 1):
        cohort=block('final',p,True) if hidden else block('tiny')
        for s,h in cohort:
            obs,g=inputs(s,h);f=set(chain.from_iterable(obs))
            assert len(g)==40 and len(f)==146
            for q,c,paths,ans in g:
                assert all(set(a)<=f for a in paths)
                assert not re.search(r'\b'+re.escape(ans)+r'\b',q,flags=re.I)
        for k in names():
            dest=folder/(str(p)+'_'+k.replace(':','-')+'.gz')
            if hidden and dest.exists():assert gz(dest)['sig']==sig;continue
            signal.signal(signal.SIGALRM,timeout);signal.setitimer(signal.ITIMER_REAL,6.9)
            try:
                t=now();r=invoke(k,cohort)
                r.update(sig=sig,key=k,part=p,secs=now()-t,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
                writegz(dest,r)
                print(stage,p,k,round(now()-t,4))
            finally:signal.setitimer(signal.ITIMER_REAL,0)
    if hidden:(folder/'DONE').write_text(sig)
    else:dump('data/pass.json',dict(sig=sig))
if __name__=='__main__':grade_all(sys.argv[1])
