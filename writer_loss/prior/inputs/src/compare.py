"""Rank then score stored text. Neither witnesses nor reference facts are inputs to the rankers."""
from policies import *
import judge, memory,ast
def official(name,path):
    node=next(n for n in ast.parse(Path('assets/upstream',path+'.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name==name)
    space=dict(np=np,defaultdict=collections.defaultdict,RRF_K=60,Any=object)
    exec(compile(ast.Module(body=[node],type_ignores=[]),path,'exec'),space)
    return space[name]
kadane=official('KadaneDial','dycp')
rrf=official('weighted_rrf','fusion')
class View:
    def __init__(self,x):self.x=x
    def detach(self):return self
    def squeeze(self):return self
    def numpy(self):return self.x
def official_span(r):
    return kadane(View(r)) if len(r)>1 and r.std()>1e-7 else [(0,0)]
def official_rrf(a,b):
    items=[{'id':i} for i in range(a.shape[1])]
    return np.array([[z['id'] for z in rrf([items[i] for i in u],[items[i] for i in v],.5,len(u))] for u,v in zip(order(a),order(b))])
def variants(x,qs,arm,cache,subset=None,short=False,blind=False):
    n=len(x);bm=lexical(invindex(x),qs)
    yield 'bm25',order(bm),0,0,None
    yield 'spread',order(spread(x,bm)),0,0,None
    if not short:
        for seed in [17,29,43]:
            yield 'random'+str(seed),order(np.random.default_rng(seed).random(bm.shape)),0,0,None
        yield 'forward',order(spread(x,bm,mode='forward')),0,0,None
        yield 'back',order(spread(x,bm,mode='back')),0,0,None
        for mode in ['both','before','after']:yield 'bm_'+mode,force(x,bm,mode),0,0,None
        # Diminishing returns across terms covered by earlier selections.
        for k in ('pair','block','window4'):
            g=groups(x,k);a=lexical(invindex([visible(x,i,k) for i in g]),qs)
            yield 'bm_'+k,flatten(order(a),g,n),0,0,None
    for model in ('mini','e5'):
        if model not in cache:continue
        z=cache[model];key=arm+'__one'
        if key not in z:continue
        docs=z[key] if subset is None else z[key][subset]
        for bits in ([16,1] if short and model=='mini' else [16] if short else [16,8,4,1]):
            rec,data=quant(docs,bits)
            den=z['Q']@rec.T
            tag=model+('' if bits==16 else str(bits));sz=len(data)
            yield tag,order(den),sz,0,None
            hy=norm(den)+norm(bm)
            yield tag+'_hy',order(hy),sz,0,None
            if bits!=16 or short:continue
            yield tag+'_rrf',official_rrf(bm,den),sz,0,None
            yield tag+'_spread',order(spread(x,hy)),sz,0,None
            yield tag+'_mf',force(x,fused(x,qs,den,bm)),sz,0,None
            yield tag+'_mfsolo',order(fused(x,qs,den,bm)),sz,0,None
            yield tag+'_after',force(x,hy,'after'),sz,0,None
            for k in ['pair','block','window4']:
                if arm+'__'+k not in z or subset is not None:continue
                alt=z[arm+'__'+k];pd=z['Q']@alt.astype('f').T
                g=groups(x,k);ps=alt.nbytes
                yield tag+'_'+k,flatten(order(pd),g,n),ps,0,None
                if k=='block':
                    o,lim=dycp(x,pd,official_span)
                    yield tag+'_dycp',o,ps,0,lim
                if k=='pair':
                    yield tag+'_joint',order(joint(x,den,pd)),ps+sz,0,None
                    yield tag+'_joint_hy',order(joint(x,hy,pd)),ps+sz,0,None
    if subset is not None or 'mini' not in cache:return
    z=cache['mini'];key=arm+'__one'
    if key not in z:return
    den=z['Q']@z[key].astype('f').T;sz=z[key].nbytes
    for name in ['ce','bge']:
        if name not in cache or key not in cache[name]:continue
        c=cache[name];hy=norm(den)+norm(bm);A=arm+'__'
        s=c[key];p=c[A+'pair'];inds=c[A+'hy']
        for typ,base in [('hy',hy),('lex',bm),('den',den)]:
            if A+typ not in c:continue
            a=c[A+typ]
            # GPU shortlist positions are frozen. Float accumulation on CPU may break near ties.
            assert (np.take_along_axis(base,a,axis=1).min(1)+.001>=np.take_along_axis(base,order(base)[:,:a.shape[1]],axis=1).min(1)).all()
            for l in ([8,16,32] if typ in ['hy','lex'] else [32]):
                idx=a[:,:l];out=shortlist(s,idx,base)
                yield name+'_'+typ+str(l),order(out),0 if typ=='lex' else sz,idx.shape[1],None
        v=shortlist(s,inds,hy)
        for mode in ['both','before','after']:yield name+'_'+mode,force(x,v,mode),sz,inds.shape[1],None
        pp=z[A+'pair'];pd=z['Q']@pp.astype('f').T
        g=groups(x,'pair');pc=c[A+'pairtop']
        yield name+'_pair',flatten(order(shortlist(p,pc,pd)),g,n),pp.nbytes,pc.shape[1],None
        peers=[set() for _ in x]
        for e,t in enumerate(g):
            if len(t)>1:
                for i in t:peers[i].add(e)
        calls=inds.shape[1]+np.mean([len(set().union(*(peers[i] for i in row))) for row in inds])
        for m in ['max','transfer','directed','lift']:
            yield name+'_'+m,order(exchange(x,s,p,inds,hy,m)),sz,calls,None
def write(s,folder,kind,qs,cache,arm,subset,short,select=None):
    x=s['records'];cost=np.array([memory.tokens(i+'\n') for i in x])
    info=judge.cases(s);stats=[];attempt=now()
    for rule,perm,b,ce,limits in variants(x,qs,arm,cache,subset,short):
        if select and rule not in select:continue
        assert (np.sort(perm,axis=1)==np.arange(len(x))).all()
        start=now();answers=judge.answers(info,perm,cost,limits)
        path=folder/'audit'/s['h']/s['arm']/(rule+'.jsonl.gz')
        path.parent.mkdir(exist_ok=True,parents=True)
        with gzip.open(path,'wt',compresslevel=1) as f:
            for r in answers:
                j=r[0];u=max(r[6]);f.write(json.dumps([*r,perm[j,:u].tolist()],separators=(',',':'))+'\n')
        meta=dict(h=s['h'],arm=s['arm'],rank=rule,tokens=s['tokens'],body=s['text_bytes'],key=b,deployed=s['text_bytes']+b,ce=ce,nrows=len(x))
        stats.extend(judge.summarize(answers,meta))
    log(kind,s['h'],s['arm'],len(stats),round(now()-attempt,2))
    return stats
def run(job,cohort,mode,match,select):
    folder=Path('tables',mode+'_'+job);rs=[]
    for h in ids(cohort):
        path=Path('jobs',job,h+'.json');inp=read(path);cache={}
        for typ in ['mini','e5','ce','bge']:
            p=Path('emb',job,h,typ+'.npz')
            if p.exists():
                assert read(p.with_suffix('.json'))['digest']==sha(path.read_bytes())
                cache[typ]=dict(np.load(p))
        arms=inp['arms']
        if mode=='extra':names=sorted(x.stem for x in Path('snap',h).glob('*.json') if x.stem not in arms and x.stem!='raw_all')
        elif mode=='caps':names=sorted(x.stem for x in Path('snap',h).glob('*.json') if re.match(r'(raw|event|atom)_\w+\d$',x.stem))
        else:names=list(arms)
        for m in names:
            if not re.fullmatch(match,m):continue
            sub=None;capmode=mode=='caps';a=m
            s=read(f'snap/{h}/{m}.json')
            if capmode:
                a=s['base'];a=a if a=='raw' else a+'_all'
                src={y:i for i,y in enumerate(arms[a]['records'])}
                sub=np.array([src[x] for x in s['records']])
            elif mode!='extra':assert arms[m]['sha']==s['sha'] and arms[m]['records']==s['records']
            if m=='raw':
                s2=read(f'snap/{h}/raw_all.json')
                assert s2['records']==s['records']
                s=s2
            rs+=write(s,folder,mode,inp['qs'],cache,a,sub,mode in ('caps','extra'),select)
        table(folder/(h+'.csv'),[r for r in rs if r['h']==h])
    table(folder/'scores.csv',rs)
    reduced=[]
    for (arm,rank,kind,cut),g in group(rs,'arm rank kind cut').items():
        n=sum(j['n'] for j in g);ok=sum(j['ok'] for j in g)
        reduced.append(dict(arm=arm,rank=rank,kind=kind,cut=cut,histories=len(g),n=n,complete=ok,micro=100*ok/n,
            **{i:np.mean([j[i] for j in g]) for i in 'rate fraction spent returned tokens body key deployed ce nrows'.split()},
            **{i:sum(j[i] for j in g) for i in 'missing conflict lost partial'.split()}))
    table(folder/'summary.csv',reduced)
if __name__=='__main__':
    run(*sys.argv[1:4],sys.argv[4] if len(sys.argv)>4 else '.*',sys.argv[5].split(',') if len(sys.argv)>5 else None)
