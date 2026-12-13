"""Score-only analysis. Never calls a ranking or training function."""
from bench import *
import csv,beat
folder=Path('scores/hidden')
T=Path('tables');T.mkdir(exist_ok=True)
def save(file,data):
    with open(T/(file+'.csv'),'w') as f:
        w=csv.DictWriter(f,data[0]);w.writeheader();w.writerows(data)
lock=read(folder/'lock.json')
assert lock['sig']==(folder/'DONE').read_text()==read('data/pass.json')['sig']
keys='pres full b80 one multi time open b48 b128 b256 k1 k3 k5 k10 k20 frac oracle spent tokens bytes utf8 write load index search'.split()
X={};counter=[];data=[];raw=[];allpairs=[]
for name in lock['methods']:
    rows=[]
    for p in range(6):
        o=gz(folder/f"{p}_{name.replace(':','-')}.gz")
        assert (o['part'],o['sig'],o['key'])==(p,lock['sig'],name)
        counter.append(dict(method=name,block=p,wall=o['secs'],process_KiB=o['rss']))
        rows+=o['rows']
    if name=='mirror':allpairs=rows;continue
    assert [(r['seed'],r['family']) for r in rows]==[v for p in range(6) for v in block('final',p,True)]
    for r in rows:
        assert len(r['items'])==40 and len(r['steps'])==12
        for j,a in enumerate(r['items']):
            assert j==a['i'] and (a['need']>=a['floor'] or not a['full'])
            for b in B:assert a['b'+str(b)]==int(a['need']<=b)
        raw.append(dict(name=name,seed=r['seed'],family=r['family'],**{k:r[k] for k in keys}))
    X[name]={k:np.asarray([r[k] for r in rows]) for k in keys}
    data.append(dict(method=name,**{k:v.mean() for k,v in X[name].items()}))
save('hidden',data);save('hidden_by_history',raw);save('runtime',counter)
print('Costs',np.percentile([c['wall'] for c in counter],[0,50,100]))
print('method   B80   multi   time   open   B128   k5  bytes  query')
for a in sorted(data,key=lambda x:-x['b80']):
    print(a['method'],*[round(100*a[k],2) for k in ['b80','multi','time','open','b128','k5']],round(a['bytes']),round(a['search'],3))
res=[];draw=np.random.default_rng(7611).integers(24,size=(20000,24))
def contrast(a,b,k='b80'):
    x=X[a];y=X[b];d=x[k]-y[k];e=beat.effect(d)
    lo,hi=np.percentile(d[draw].mean(1),[2.5,97.5]);f=[d[j::2].mean() for j in (0,1)]
    fair=np.all(x['bytes']<=y['bytes']) and np.all(x['pres']>=y['pres']) and x['search'].mean()<10
    res.append(dict(policy=a,reference=b,metric=k,difference_pp=e['diff']*100,lo_pp=lo*100,hi_pp=hi*100,se_pp=e['se']*100,z=e['z'] if e['se']>1e-10 else 'constant',**dict(zip(world.FINAL,np.asarray(f)*100)),win=sum(d>0),tie=sum(d==0),loss=sum(d<0),passes=beat.gate(d,f,'final',k,fair)))
for line in [
    'posterior:hidden-bits net:hidden net:deep net:grammar net:nn posterior:hidden-blind',
    'posterior:hidden-guard posterior:hidden-bits',
    'net:linear net:joint net:nn','net:hidden net:linear net:nn','net:hard net:linear','net:nn net:grammar','net:deep net:hidden net:nn',
    'posterior:linear-list net:linear posterior:linear-mass posterior:linear-exact posterior:linear-greedy net:marginal',
    'posterior:linear-exact posterior:linear-greedy net:linear','posterior:hidden-list posterior:hidden-exact net:hidden',
    'net:marginal net:linear','route:defer route:hops route:clock route:swap bridge:outside stem content bm25 knap ppr pair',
    'pack:typedday pack:typed bm25','pack:split pack:event bm25','pack:column bm25','bm25 base:raw random base:latest']:
    a,*refs=line.split()
    for b in refs:
        for k in ['b80','b48','b128','b256','k5',*CATS]:contrast(a,b,k)
save('paired',res)
qrows=[];mr=[]
for m,n in zip(allpairs[::2],allpairs[1::2],strict=True):
    assert (m['i'],n['i'])==(0,1) and (m['subject'],m['seed'])==(n['subject'],n['seed'])
    assert m['grams']==n['grams']==[1,1,0,0]
    pair={k:m[k] for k in 'seed family subject c d u k upper80 upper128 same sameval separate80'.split()}
    for key in 'correct wrong hidden deep linear phrase deepbit abstain hidden128 linear128 deep128 phrase128 deepbit128 abstain128'.split():
        pair[key]=(m[key]+n[key])/2
    pair['fits128']=int(m['u']<=128)
    for key in ['hidden','linear','abstain','deep','phrase']:
        assert pair[key]<=m['upper80'] and m[key+'top']==n[key+'top']
        assert pair[key+'128']<=m['upper128']
    qrows.append(pair)
save('mirror',qrows)
for seed in sorted(set(r['seed'] for r in qrows)):
    rows=[r for r in qrows if r['seed']==seed]
    mr.append(dict(seed=seed,family=rows[0]['family'],pairs=len(rows),**{k:np.mean([r[k] for r in rows]) for k in list(rows[0])[3:]}))
assert len(mr)==24
save('mirror_by_history',mr)
for fam in ['both',*world.FINAL]:
    rr=[r for r in mr if fam in ('both',r['family'])]
    print('mirror',fam,sum(r['pairs'] for r in rr),{k:round(np.mean([r[k] for r in rr]),4) for k in list(rr[0])[3:]})
for fits in [1,0]:
    rr=[r for r in qrows if r['fits128']==fits]
    if rr:print('U<=128',fits,len(rr),np.mean([r['abstain128'] for r in rr]))
for k in ['c','d','u']:print(k,np.percentile([r[k] for r in qrows],[0,50,100]))
def gate(k,var):
    f=Path(f'scores/grid/gate_{var}_{k}.gz')
    return gz(f if f.exists() else f'scores/baselines/gate_atomic_{k}_{var}.gz')['mean']
def ave(d):return {k:np.mean([x[k] for x in d]) for k in ['b48','b80','b128','k5']}
ranks=[]
for k in 'bm25 ppr knap mmr_0.5 tfidf pair content prf_5_0.2 neighbor_2 lookup random cover'.split():
    g=ave([gate(k,v) for v in ['plain','paraphrase']])
    r=ave([i['mean'] for p in range(3) for i in gz(f'scores/rep/{p}/{k}.gz')['views'].values()])
    for cut in r:ranks.append(dict(name=k,cut=cut,gate=g[cut],rep=r[cut],hidden=X[k][cut].mean()))
save('ranks',ranks)
def rankof(x):
    v=np.round(np.array(x),10)
    return np.array([np.sum(v<z)+.5*(np.sum(v==z)+1) for z in v])
for cut in r:
    ranks3=[rankof([a[key] for a in ranks if a['cut']==cut]) for key in ('gate','rep','hidden')]
    print(cut,np.corrcoef(ranks3)[np.triu_indices(3,1)])
