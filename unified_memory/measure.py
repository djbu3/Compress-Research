from outcomes import *
def agreement():
    a=readmeta();A=[]
    for x in rows('data/subaudit.csv'):
        m=read('results/mask_map.json')[x['id'][:3]][x['view']]
        y=a[x['id'],m]
        A.append(dict(**x,method=m,primary=y['grade'],reason1=y['reason']))
    assert len(A)==96
    ca=[int(x['grade']=='sufficient') for x in A];cb=[int(x['primary']=='sufficient') for x in A]
    po=avg(i==j for i,j in zip(ca,cb));pe=avg(ca)*avg(cb)+(1-avg(ca))*(1-avg(cb))
    table('results/validation.csv',A)
    print('support subset',sum(ca),sum(cb),po,'kappa',(po-pe)/(1-pe))
    K=read('results/retrieved_map.json')
    B={(r['id'],K[r['id']][r['view']]):r['grade'] for r in rows('data/retrieved_review.csv')}
    assert len(B)==184
    table('results/support.csv',[dict(id=i,kind=read('data/gold.json')[i]['kind'],method=m,grade=z['grade'],reason=z['reason'],short=B.get((i,m+'_ce'))) for (i,m),z in a.items()])
    return B
def context_support(a,B):
    # Full-source positives have one approved route by construction.
    for r in a:
        i=r['id'];m=r['method'];f=r['stored_grade']
        if r['kind']=='clarified':i=i[:3]+'y'
        if m in ('atom_ce','event_ce'):h=B[i,m]=='sufficient'
        elif r['delivered']!=None:h=bool(r['delivered'])
        elif m in ['unified','raw']:h=True
        elif f!='source':h=f=='sufficient'
        else:h=None
        if r['kind']=='clarified' and not r['method'] in ('raw','unified'):h=None
        r['adequate']=int(h) if h!=None else None
        r['joint_safe']=int(r['joint'] and h and r['stored']) if r['answerable'] and h!=None else None
        if r['kind']=='clarified':r['stage']='clarification'
        elif r['answerable']:
            if not r['stored']:problem='write '+f
            elif not h:problem='delivery'
            elif not r['mode']:problem='action'
            elif not r['content']:problem='interpretation'
            elif not r['joint']:problem='citation'
            else:problem='success'
            r['stage']=problem
        else:r['stage']='ambiguous'
def paired(a):
    H={(x['method'],x['id']):x for x in a};lookup=list(dict.fromkeys(x['method'] for x in a));out=[]
    for m in lookup:
        for ref in ('raw','event','raw_ce','source_recent_ce','route'):
            if m==ref:continue
            for subset in ['positive','transfer','edit','all','ambiguous']:
                cases=[r for r in a if r['method']==m and r['kind']!='clarified' and (subset=='all' or (subset=='positive' and r['answerable']) or (subset=='transfer' and r['h'][0]=='t') or (subset=='edit' and r['want']=='EDIT') or (subset=='ambiguous' and r['want']=='ASK'))]
                groups=group(cases,'h')
                for k in dict(positive='value joint joint_safe exact',transfer='value joint',edit='update wrong_edit',all='decision wrong_edit',ambiguous='ask commit')[subset].split():
                    # Cluster paired difference, sample histories equally, retain all their probes.
                    D=np.array([[sum(r[k]-H[ref,r['id']][k] for r in U),len(U)] for U in groups.values()])
                    rng=np.random.default_rng(7619)
                    ix=rng.integers(0,len(D),size=(10000,len(D)))
                    b=D[ix].sum(1);z=b[:,0]/b[:,1];lo,hi=np.percentile(z,[2.5,97.5])
                    out.append(dict(method=m,ref=ref,subset=subset,metric=k,n=len(cases),histories=len(groups),delta=D[:,0].sum()/len(cases),lo=lo,hi=hi))
    return out
def summarize(a,model):
    main=[r for r in a if r['kind']!='clarified']
    groups=group(main,'method')
    C=[];D=[];F=[];L=[]
    for (m,),t in groups.items():
        positive=[r for r in t if r['answerable']];edit=[r for r in t if r['want']=='EDIT']
        hist=[v[0] for _,v in group(t,'h').items()]
        assert len(hist)==58
        # Per-prefix and per-turn means use different denominators intentionally.
        c=dict(method=m,**means(hist,'data_bytes storage_tokens writer_calls writer_in writer_out writer_ms unpack_us'),
               **means(t,'retrieval_ms rerank_pairs rerank_tokens decoded inputs outputs reader_ms commit_us journal_bytes'))
        c.update(writer_tokens=c['writer_in']+c['writer_out'],reader_tokens=c['inputs']+c['outputs'])
        c.update(positive=sum(r['value'] for r in positive),content=sum(r['content'] for r in positive),
          exact=sum(r['exact'] for r in positive),joint=sum(r['joint'] for r in positive),safe=sum(r['joint_safe'] for r in positive),
          decisions=sum(r['decision'] for r in t),changes=sum(r['update'] for r in edit),
          wrong=sum(r['wrong_edit'] for r in t),unverified=sum(r['unverified_edit'] for r in t),
          stored=sum(r['stored'] for r in t),support=sum(r['adequate'] for r in positive),
          asks=sum(r['ask'] for r in positive))
        C.append(c)
        counts=Counter(r['stage'] for r in positive)
        F.append(dict(method=m,**counts,unsupported_value=sum(r['value'] and not r['adequate'] for r in positive),
                      unsupported_joint=sum(r['joint'] and not r['adequate'] for r in positive)))
        by_id={r['id']:r for r in a if r['method']==m}
        ambiguous=[r for r in t if r['want']=='ASK'];Y=[]
        for x in ambiguous:
            z=by_id[x['h']+'z'];y=by_id[x['h']+'y']
            Y.append(dict(method=m,h=x['h'],first=x['op'],committed=x['commit'],asks=x['ask'],clarified=z['op'],z_change=z['update'],
             after=int(x['ask'] and z['update']),after_content=int(x['ask'] and z['content'] and z['commit']),
             wrong_after=int(x['commit'] or x['ask'] and z['wrong_edit']),burden=x['ask'],clear_change=y['update'],clear_ask=y['ask'],
             joint_pair=int(x['ask'] and y['update']),both_and_repair=int(x['ask'] and y['update'] and z['update']),
             reader_in=x['inputs']+x['ask']*z['inputs'],reader_out=x['outputs']+x['ask']*z['outputs']))
        L+=Y
        Y0={k:sum(y[k] for y in Y) for k in 'committed asks z_change after after_content wrong_after clear_change clear_ask joint_pair both_and_repair'.split()}
        D.append(dict(method=m,**Y0,unnecessary=sum(r['ask'] for r in positive),
                  missed_valid=sum(not r['update'] for r in edit),missed_content=sum(not (r['commit'] and r['content']) for r in edit),
                  user_turns=sum(r['ask'] for r in t),**means(Y,'reader_in reader_out')))
    for subset,small,big in [('storage','data_bytes','joint'),('maintenance','data_bytes writer_tokens','joint'),
             ('full','data_bytes reader_tokens writer_tokens rerank_tokens wrong asks','joint changes'),
             ('reader','reader_tokens','joint'),('deployment','data_bytes reader_tokens writer_tokens rerank_tokens','safe')]:
        def dominates(p,q):
            d=[q[k]-p[k] for k in small.split()]+[p[k]-q[k] for k in big.split()]
            return min(d)>=0 and max(d)>0
        for x in C:x['front_'+subset]=int(not any(dominates(y,x) for y in C))
    table('results/'+model+'_cost.csv',C);table('results/'+model+'_errors.csv',F)
    table('results/'+model+'_burden.csv',D);table('results/'+model+'_repairs.csv',L)
    table('results/'+model+'_paired.csv',paired(main))
def run(model,B):
    a=predicted(model);evaluate(a);context_support(a,B);frames(a,model);summarize(a,model)
    print('done',model)
if __name__=='__main__':
    B=agreement()
    for m in sys.argv[1:]:run(m,B)
