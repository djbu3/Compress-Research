"""Offline evidence proxies and paired comparisons. No generated answers."""
from analytic import *
from rank import K,B
import gzip
from time import perf_counter
CUT=['full']+['k'+str(k) for k in K]+['t'+str(t) for t in B]
FIELDS='marked sessions partial joint missing stored_missed'
def metrics(sel,masks,m,t,session):
    present=set(sel)
    got=len(m & present);all_m=int(got==len(m))
    has_sessions=int(t<={session[a] for a in present})
    return [all_m,has_sessions,got/len(m),all_m*has_sessions,int(not masks),int(bool(masks) and not all_m)]
def recover(label):
    if ':' not in label:return label,1.,-1
    k,p,r=label.split(':');return k,float(p),int(r)
def variance(cost,sz):
    """Independent and session shared probabilities have the same expectation."""
    c=np.array(cost,dtype=float)
    if len(c)==0:return [0.,0.,0.]
    v=np.add.reduceat(c,np.cumsum([0]+sz[:-1]))
    return [c.sum(),sum(c**2),sum(v**2)]
def compare(rows):
    rng=np.random.default_rng(3721)
    contrasts=[('session','independent'),('pairs','independent'),('pairs','shuffled')]
    out=[]
    for (p,cut),items in group(rows,'p cut'):
        m={(v['case'],v['arm']):v for v in items}
        cases=sorted(set(v['case'] for v in items))
        sets=contrasts if p<1 else [('session'+str(b),'message'+str(b)) for b in BUDGETS]
        for left,right in sets:
            for name,idx in [('all',cases),('r=d',[j for j in cases if not m[j,left]['multi']]),('r>d',[j for j in cases if m[j,left]['multi']])]:
                if name!='all' and (cut not in ('full','k5','t256') or p!=.5):continue
                for metric in ['marked','sessions']:
                    l=[m[q,left][metric] for q in idx];r=[m[q,right][metric] for q in idx];z=np.subtract(l,r)
                    if not len(z):continue
                    mu=z.mean();sd=z.std(ddof=1)/len(z)**.5
                    # 4k paired bootstrap on primary, 95% normal sensitivity elsewhere
                    if cut in ['full','k5','t256'] and p in [.5,1]:
                        v,w=np.unique(z,return_counts=True)
                        boot=rng.multinomial(len(z),w/len(z),size=4000)@v/len(z)
                        lo,hi=np.quantile(boot,[.025,.975]);ci='bootstrap'
                    else:
                        lo=mu-1.96*sd;hi=mu+1.96*sd;ci='normal'
                    out.append(dict(p=p,left=left,right=right,cut=cut,stratum=name,metric=metric,n=len(z),
                         first=np.mean(l),second=np.mean(r),gain=mu,lo=lo,hi=hi,ci=ci,wins=int((z>0).sum()),losses=int((z<0).sum())))
    return out
def run(split):
    clock=perf_counter()
    rec=[];costs=[];dyn=[];cache=defaultdict(list);state=[]
    fields=FIELDS.split()
    out=gzip.open(f'runs/{split}_seed.jsonl.gz','wt',compresslevel=1)
    for j,lab,x,status in classified(split):
        result=load(f'runs/ranked/{j}.json')
        sh=load(f'runs/shape/{j}.json')
        sz=sh['blocks'];n=sum(sz);cc=sh['cost'];nb=sh['size'];all_ids=list(range(n))
        if status=='eligible':
            mm,target=marks(lab,x['order']);t=set(target);offset=np.cumsum([0]+sz)
            m={int(offset[s]+v) for s,v in mm}
            ses_map=[s for s,v in enumerate(sz) for _ in range(v)]
            first=max(ses_map[i] for i in m)
            multi=int(len(m)>len({ses_map[i] for i in m}))
            mlen=sum(sh['length'][idx] for idx in m)
        tapes=[threshold_stream(sz,seed,j) for seed in SEEDS[:result['nseeds']]]
        tmp=defaultdict(list);sums=defaultdict(list)
        full,vi,vs=variance(cc,sz)
        for label,z in result['results'].items():
            arm,p,seed=recover(label);nr,tokens,bts,order,cuts,spent,latency=z
            if seed>=0:sel=np.flatnonzero(tapes[seed][arm]<p).tolist()
            elif label=='full':sel=all_ids
            else:sel=result['caps'][arm][-1][1]
            assert len(sel)==nr and sum(cc[i] for i in sel)==tokens and sum(nb[i] for i in sel)==bts
            assert set(order)<=set(sel) and len(order)==len(set(order))
            starts=0
            if status=='eligible':
                complete=m<=set(sel)
                fs=complete if seed>=0 or label=='full' else m<=set(result['caps'][arm][first][1])
                # FIFO can only lose prefix records after eligibility. Independent writes never change a past decision.
                assert not complete or fs
                obs=[metrics(sel,complete,m,t,ses_map)]
                for nd,c in zip(cuts,spent):
                    positions=order[:nd];assert c==sum(sh['length'][v] for v in positions)
                    obs.append(metrics(positions,complete,m,t,ses_map))
                assert all(k<=b for k,b in zip(spent[-4:],B))
                tmp[arm,p].append(obs)
                state.append(dict(case=j,arm=arm,p=p,seed=seed,first=first,acquired=int(fs),lost=int(fs and not complete),held=int(complete)))
                cache[arm,p,seed].append((int(complete),obs[-3][0]))
                out.write(json.dumps([j,label,obs],separators=(',',':'))+'\n')
            sums[arm,p].append([nr,tokens,bts,latency/1e6,*spent])
        for (arm,p),vals in sums.items():
            a=np.array(vals);v=a.mean(axis=0)
            stat=vi if arm=='independent' else vs if arm=='session' else 0
            sigma2=p*(1-p)*stat
            costs.append(dict(case=j,arm=arm,p=p,eligible=int(status=='eligible'),all_tokens=int(full),n=v[0],tokens=v[1],bytes=v[2],rank_ms=v[3],pred_tokens=p*full if p<1 else '',expected_var=sigma2 if stat else '',observed_var=np.mean((a[:,1]-p*full)**2) if stat else '',**{c:v[u+4] for u,c in enumerate(CUT[1:])}))
            if status!='eligible':continue
            obs=np.mean(np.array(tmp[arm,p]),axis=0)
            for c,line in zip(CUT,obs):
                rec.append(dict(case=j,arm=arm,p=p,cut=c,multi=multi,r=len(m),d=len({ses_map[i] for i in m}),mlen=mlen,**dict(zip(fields,line))))
        dyn.append(dict(case=j,sessions=len(sz),total_tokens=int(full),tokenize_s=sh['tok_s'],pack_s=sh['pack_s'],features_s=result['feature_ns']/1e9,tape_s=result['tape_ns']/1e9,
                    **{k:v/1e9 for k,v in result['cap_ns'].items()}))
        if j%100==0:print(split,'scored',j,len(rec),round(perf_counter()-clock,2))
    out.close()
    save(split+'_case',rec);save(split+'_charges',costs);save(split+'_times',dyn);save(split+'_acquisition',state)
    save(split+'_summary',[dict(arm=arm,p=p,cut=c,n=len(rows),**means(rows,FIELDS)) for (arm,p,c),rows in group(rec,'arm p cut')])
    save(split+'_budget',[dict(arm=arm,p=p,histories=len(rows),**means(rows,'n tokens bytes rank_ms pred_tokens expected_var observed_var '+' '.join(CUT[1:]))) for (arm,p),rows in group(costs,'arm p')])
    save(split+'_timeline',[dict(arm=arm,p=p,n=len(rows),**means(rows,'acquired lost held')) for (arm,p),rows in group(state,'arm p')])
    save(split+'_replicas',[dict(arm=k,p=p,seed=s,stored=np.mean(z,axis=0)[0],t256=np.mean(z,axis=0)[1]) for (k,p,s),z in cache.items()])
    save(split+'_strata',[dict(arm=arm,p=p,cut=c,multi=v,n=len(rows),**means(rows,FIELDS)) for (arm,p,c,v),rows in group(rec,'arm p cut multi')])
    if split=='test':save(split+'_paired',compare(rec))
    print('done',round(perf_counter()-clock,3))
if __name__=='__main__':run(sys.argv[1])
