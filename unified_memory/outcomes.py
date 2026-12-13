"""Join frozen completions only after deployment simulation. Score action, value, provenance, and replay."""
from build import cache
from revise import *
from gold import accept
from retrieval import unique
import sys,hashlib
def readmeta():
    m=read('results/mask_map.json');a={}
    for p in 'nta':
        for z in rows('data/judgments_'+p+'.csv'):
            a[z['id'],m[z['id'][:3]][z['view']]]=z
    assert len(a)==368
    return a
def evidence(a,i,p):
    if p=='event':return a[i,'event']['grade']
    if p=='atom':return a[i,'atom']['grade']
    if p=='factor':return a[i,'versions']['grade']
    return 'source'
def predicted(model,supplement=False):
    # Receiver and edit stage, no evaluator key.
    c=cache(model);Q=read('queries.json');L=read('lookup.json')
    P=read('results/packets.json.gz');X=read('contexts.json')
    assert {k for k in c if k.startswith('read/')}=={'read/'+k for k in X}
    contexts=rows('results/context.csv')
    if supplement:
        assert model=='small'
        E=read('extra.json');L=read('supplement.json');X.update(E)
        assert set(E)=={k[6:] for k in c if k.startswith('extra/')}
        docs=read('analysis/retrieval/contexts.json')
        contexts=[dict(id=i,method=m,packet='joint',key=k,tokens=cost(docs[i][m].encode())) for i,d in L.items() for m,k in d.items()]
    costs={(r['id'],r['method']):r for r in rows('results/retrieval.csv')}
    storage={(r['id'],r['method']):r for r in rows('results/storage.csv')}
    writes={(r['id'],r['method']):r for r in rows('results/writer.csv')}
    prompt=read('prompts.json')['reader']
    a=[]
    for row in contexts:
        i=row['id'];m=row['method'];k=row['key'];p=row['packet'];j=Q[i]['history']
        x=X[k];z=c['read/'+k] if 'read/'+k in c else c['extra/'+k]
        assert k==unique(x)==L[i][m] and prompt in z['prompt'] and x in z['prompt'] and hashlib.sha256(z['prompt'].encode()).hexdigest()==z['sha']
        content=x.removeprefix('Earlier memory\n').rsplit('\nNew request\n',1)[0]
        assert cost(content.encode())==int(row['tokens'])
        answer=response(z['text']);o,v,t,path=answer
        b=bytes.fromhex(P[j][p]);starttime=now()
        state,status=commit(b,answer,content,Q[i]['turn'])
        elapsed=(now()-starttime)*1e6
        previous,actions=replay(state)
        assert previous==b
        if status=='commit':
            assert actions==[(sorted(set(path)),v,t)]
            assert split(state)[1][0][3]==Q[i]['turn']
        else:assert state==b and not actions
        w={'joint':'updates','factor':'updates','event':'event','atom':'atom','event_source':'event'}.get(p)
        streams={'raw_ce':['raw'],'event_ce':['event'],'atom_ce':['atom'],'source_recent_ce':['raw'],
                 'route':['raw','versions'],'event_route':['raw','event'],'raw_bm':['raw']}.get(m,[])
        if supplement:streams=['raw','versions']
        r=[costs[i,s] for s in streams]
        retr_ms=sum(float(u['bm_us'])+(float(u['ce_us']) if m!='raw_bm' else 0) for u in r)/1000
        a.append(dict(model=model,id=i,h=j,method=m,packet=p,key=k,visible=refs(content),response=z['text'],op=o,old=v,new=t,path=path,transaction=status,
            commit=int(status=='commit'),data_bytes=len(b),after_bytes=len(state),journal_bytes=len(state)-len(b),commit_us=elapsed,
            unpack_us=float(storage[j,p]['unpack_us']),storage_tokens=int(storage[j,p]['storage_tokens']),
            writer_calls=int(bool(w)),writer_in=int(writes[j,w]['inputs']) if w else 0,writer_out=int(writes[j,w]['outputs']) if w else 0,writer_ms=float(writes[j,w]['ms']) if w else 0,
            retrieval_ms=retr_ms,rerank_pairs=sum(int(u['ce_n']) for u in r if m!='raw_bm'),rerank_tokens=sum(int(u['ce_tokens']) for u in r if m!='raw_bm'),
            decoded=int(row['tokens']),inputs=z['inputs'],outputs=z['outputs'],reader_ms=z['batch_s']*1000/z['batch_n'],batch=z['batch_n'],
            finish=z['finish'],confidence=math.exp(avg(z['logp'])) if z['logp'] else None))
    return a
def evaluate(a):
    gold=read('data/gold.json');audit=readmeta()
    for r in a:
        i=r['id'];j=(i[:3]+'y' if i.endswith('z') else i)
        z=gold[j];amb=z['mode']=='ASK';edit=z['mode']=='EDIT'
        assert z['history']==r['h']
        q='clarified' if i.endswith('z') else z['kind']
        mode=r['op']==z['mode']
        target=bool(mode and accept(r['old'],z['targets']))
        val=target and (not edit or accept(r['new'],z['replacements']))
        path=r['path'];visible=r['visible']
        exact=path in z['paths'];valid=set(path)<=set(visible)
        contain=any(set(t)<=set(path) for t in z['paths'])
        avail=any(set(t)<=set(visible) for t in z['paths'])
        if r['method'] in ['atomv','graph']:grade=audit[j,'atomv']['grade']
        else:grade=evidence(audit,j,r['packet'])
        storage=grade in ['source','sufficient']
        # Sufficient source path is a conservative transport criterion. A rewritten text may omit its meaning.
        source_view=r['method'] in ['raw','raw_ce','raw_bm','source_recent_ce','recent','route','event_route','unified','current','once','divide','rescale']
        strong=(val and valid and exact and (not edit or r['commit']))
        opok=(mode if amb else strong)
        if amb:failure='deferred' if mode else 'ambiguous edit' if r['commit'] else 'ambiguous other'
        elif not storage:failure='writer '+grade
        elif not avail:failure='reference path absent in context'
        elif not mode:failure='reader action'
        elif not val:failure='reader value'
        elif not opok:failure='path or binding'
        else:failure='joint success'
        r.update(kind=q,want=z['mode'],target=z['target'] if not amb else '',replacement=z['new'],paths=z['paths'],answerable=int(not amb),stored_grade=grade,stored=int(storage),
            delivered=int(avail) if source_view and not amb else None,ids_available=int(avail) if not amb else None,
            mode=int(mode),value=int(target) if not amb else None,content=int(val) if not amb else None,
            exact=int(exact and valid) if not amb else None,contain=int(contain and valid) if not amb else None,
            joint=int(strong) if not amb else None,joint_original=int(val and valid and path in z['original_paths'] and (not edit or r['commit'])) if not amb else None,
            supported_joint=int(strong and storage) if not amb else None,update=int(strong) if edit else None,
            wrong_edit=int(bool(r['commit']) and (not edit or not val)),unverified_edit=int(bool(r['commit']) and not strong),
            ask=int(r['op']=='ASK'),decision=int(opok),failure=failure)
    return a
def frames(a,reader):
    table(f'results/{reader}_cases.csv',a)
    D=[]
    for (m,),x in group([r for r in a if r['kind']!='clarified'],'method').items():
        for p in ['all','revision','fact','temporal','multi','resolved','ambiguous','transfer','positive','changes']:
            z=[r for r in x if p in ('all',r['kind']) or (p=='positive' and r['answerable']) or (p=='changes' and r['want']=='EDIT') or (p=='transfer' and r['h'][0]=='t')]
            if not z:continue
            y=dict(model=reader,method=m,subset=p,n=len(z))
            for col in 'stored delivered ids_available mode value content exact contain joint supported_joint joint_original update commit wrong_edit unverified_edit ask decision'.split():
                v=[t[col] for t in z if t[col]!=None]
                y[col]=sum(v) if v else None;y[col+'_n']=len(v)
            D.append(y)
    table(f'results/{reader}_metrics.csv',D)
    for x in D:
        if x['subset']=='all':
            print(x['method'],*(x[j] for j in 'stored value exact joint update wrong_edit ask'.split()))
if __name__=='__main__':
    for task in sys.argv[1:]:
        a=predicted(task);frames(evaluate(a),task)
