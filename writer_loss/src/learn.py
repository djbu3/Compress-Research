from risk import *
from functools import lru_cache
@lru_cache(None)
def labels(name,kind):
    with open('gpu/labels/'+name+'_'+kind+'.jsonl') as f:
        records=[json.loads(x) for x in f]
    t={(r['id'],r['i']):r for r in records};assert len(records)==len(t)
    return t
def syn(name):
    src=read('graph/'+name+'.json')
    for j,s in enumerate(src):
        z=read(f'gpu/writers2/event/conv-{name}/{j+1:03}.json')
        s['event']=memory.generated(s,z);s['raw']=memory.raw_session(s)
    return src
def train_rows(name,mode='raw'):
    real=name in ['dev','test']
    a=labels('real' if real else name,mode if real else 'fact')
    sessions=[s for s in read('data/real.json') if s['id'].split('-')[0] in ids(name)] if real else syn(name)
    rows=[]
    for s in sessions:
        for r in features(s,mode):
            i=r['i'];u=s['id']
            if real:y=a[u,i]['y']=='M'
            else:y=any(a[u,k]['y']=='M' for k,z in enumerate(s['facts']) if z['turn']==i)
            rows.append(dict(**r,y=int(y),uid=u,h=u.rsplit('-',1)[0]))
    return rows
def adaptive():
    real=train_rows('dev');g=train_rows('seed')
    valid=lambda r:int(r['h'].split('-')[-1])%3==0
    tr=[r for r in g if not valid(r)];va=[r for r in g if valid(r)]
    m=fit(real,tr);pred={(r['uid'],r['i']):p for r,p in zip(va,predict(va,m))}
    d=collections.defaultdict(list);a=labels('seed','fact')
    for s in syn('seed'):
        for i,z in enumerate(s['facts']):
            key=s['id'],z['turn']
            if key in pred:d[z['kind']].append((int(a[s['id'],i]['y']=='M'),pred[key]))
    rates={k:np.mean([b*(1-u) for b,u in v]) for k,v in d.items()}
    table('tables/target.csv',[dict(kind=k,n=len(v),failure=np.mean([b for b,u in v]),mean_p=np.mean([u for b,u in v]),residual=rates[k]) for k,v in d.items()])
    emit('design/error.json',rates);emit('design/seed_model.json',m);print(rates)
def models(phase):
    t0=now();real=train_rows('dev');atom=train_rows('dev','atom')
    out=dict(E3=fit(real),Pre=fit(real,pre=True),E3A=fit(atom))
    if phase!='real':
        g=train_rows('seed');c=train_rows('control')
        out.update(E4=fit(real,g),Graph=fit(g),E5R=fit(real,g+c))
    if phase=='all':
        b=train_rows('adaptive');out.update(E5=fit(real,g+b),Pre5=fit(real,g+b,True))
    print('training',phase,now()-t0)
    for k,m in out.items():
        path=Path('models',k+'.json')
        if path.exists():assert m==read(path)
        else:emit(path,m)
        print(k,m['n'],m['iter'],path.stat().st_size)
if __name__=='__main__':
    if sys.argv[1]=='adaptive':adaptive()
    else:models(sys.argv[1])
