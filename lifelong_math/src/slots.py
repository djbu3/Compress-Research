"""Offline screens for frozen label and rank archives. No writer or ranking decisions."""
from envstudy import *
import zlib

OUT=Path("screens")
ARMS=("raw_all","B1_F","JG_F","event_all","atom_all")
MONTH=r"(?:January|February|March|April|(?-i:May)|June|July|August|September|October|November|December)"
CALENDAR=re.compile(rf"\b(?:(?:\d{{1,2}}(?:st|nd|rd|th)?\s+)?{MONTH}(?:\s+\d{{1,2}}(?:st|nd|rd|th)?)?(?:,?\s+(?:19|20)\d\d)?|(?:19|20)\d\d|\d{{1,2}}[:/]\d{{1,2}}(?:/\d{{2,4}})?)\b",re.I)
TIME=re.compile(r"\b(?:when|date|how long|how soon|what time|last|next|before|after|ago|yesterday|tomorrow|today|weekends?|(?:day|night|week|month|year|hour|minute|season)s?|(?:mon|tues|wednes|thurs|fri|satur|sun)day|spring|summer|fall|autumn|winter)\b",re.I)
REST={
 "quantity":r"how many|how much|number of|\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|hundred|thousand|both|half|pair",
 "role":r"(?:mother|father|mom|dad|parent|partner|spouse|daughter|son|child|kid|sister|brother|sibling|friend|boyfriend|girlfriend|husband|wife|cousin|uncle|aunt|colleague|coworker|neighbor|teacher|boss|teammate|mentor|relationship|family)s?|children|married",
 "modality":r"would|should|could|may|might|can|will|likely|unlikely|want(?:s|ed)?|plan(?:s|ned|ning)?|hop(?:e|es|ed|ing)|intend(?:s|ed)?|wish(?:es|ed)?|consider(?:s|ed|ing)?|going to|dream(?:s|ed)?",
 "negation":r"no|not|never|none|without|neither|nor|cannot|\w+n['’]t|refus(?:e|ed|es)|avoid(?:s|ed)?|lack(?:s|ed)?"
}
def tags(text):
    stripped=CALENDAR.sub(" ",text)
    t={k for k,v in REST.items() if re.search(r"\b(?:"+v+r")\b",stripped,re.I)}
    if stripped!=text or TIME.search(text): t.add("time")
    return t
def strata(t):
    return ["all",*sorted(t),*["other_"+k for k in ("time","quantity") if k not in t]]
def screening():
    scores={(r['arm'],r['rank']):r['folder'] for r in readcsv(D/'tables/report/systems.csv')}
    facts=[];delivs=[]
    for h in TEST:
        texts=read(BASE/f'audit/sets/conv-{h}.json')['atoms']
        queries=qs(h)
        for a in ARMS:
            info=reviewed(state(h,a));uniq={}
            for i,k,_,_,_,atoms in info:
                if k!='positive':continue
                for j,both in atoms.items():
                    assert uniq.setdefault(j,both)==both
            for j,(pos,neg) in uniq.items():
                facts.append(dict(h=h,arm=a,id=j,slot=tags(texts[j]),support=int(bool(pos) and not neg),conflict=int(bool(neg))))
            ranks={}
            for rank in ('mini','mini_hy'):
                folder=scores.get((a,rank))
                if folder:
                    cache=gzrows(D/'tables'/folder/'audit'/h/a/(rank+'.jsonl.gz'))
                    ranks[rank]={r[0]:int(r[4][CUTS.index('b256')]=='E') for r in cache if r[1]=='positive'}
            if len(ranks)==2:
                for i,k,_,_,_,atoms in info:
                    if k!='positive':continue
                    m,y=[ranks[r][i] for r in ('mini','mini_hy')]
                    delivs.append(dict(h=h,arm=a,id=i,query=tags(queries[i]),required=set().union(*(tags(texts[j]) for j in atoms)),mini=m,hybrid=y,delta=y-m))
    for name,rows,by,fields in [('support',facts,['slot'],['support','conflict']),('retrieval',delivs,['query','required'],['mini','hybrid','delta'])]:
        hist=[];agg=[]
        for basis in by:
            expanded=[dict(h=r['h'],arm=r['arm'],tag=t,basis=basis,**{v:r[v] for v in fields}) for r in rows for t in strata(r[basis])]
            for (h,a,t),rs in group(expanded,'h arm tag').items():
                hist.append(dict(h=h,arm=a,tag=t,basis=basis,n=len(rs),**{k:pct([r[k] for r in rs]) for k in fields}))
        for (a,t,b),g in group(hist,'arm tag basis').items():
            ci=boot([r[fields[0] if name=='support' else 'delta'] for r in g])
            agg.append(dict(arm=a,tag=t,basis=b,H=len(g),n=sum(r['n'] for r in g),
                   **{k:np.mean([r[k] for r in g]) for k in fields},lo=ci['lo'],hi=ci['hi'],wins=ci['wins']))
        table(OUT/f'{name}_hist.csv',hist);table(OUT/f'{name}.csv',agg)
        dumpgz(OUT/f'{name}_private.gz',({k:sorted(x) if type(x)==set else x for k,x in r.items()} for r in rows))
def deflate(data):
    c=zlib.compressobj(level=6,wbits=-15)
    return len(c.compress(data)+c.flush())
def vec(h,a,m):
    split='dev' if h in DEV else 'test'
    with np.load(D/'emb'/split/h/f'{m}.npz') as z:
        v=z[('raw' if a=='raw' else a+'_all')+'__one'].astype('f')
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=1,keepdims=True))
def examples(h,a):
    lines=endpoints(h,a)['records']
    v={m:vec(h,a,m) for m in ('mini','e5')}
    assert all(len(z)==len(lines) for z in v.values())
    data=[(g[2].lstrip()+'\n').encode() if (g:=memory.DATE.match(l)) else None for l in lines]
    lengths=[deflate(x) if x else None for x in data]
    empty=deflate(b'')
    for i,j in spans.edges(lines):
        x,y=data[i],data[j]
        if not x or not y:continue
        left,right=set(words(x.decode())),set(words(y.decode()))
        shared=left&right
        def first(b):
            z=re.match(rb"^[A-Za-z]{2,}(?=[ |'])",b)
            return z[0] if z else None
        k=first(x)
        save=len(k) if k and k==first(y) else 0
        yield dict(h=h,arm=a,idx=i,left=len(x),right=len(y),short=min(len(x),len(y)),
                   jac=len(shared)/max(1,len(left|right)),matches=len(shared),same=int(save>0),
                   prefix=save,joint=lengths[i]+lengths[j]-deflate(x+y)-empty,
                   **{m:float(z[i]@z[j]) for m,z in v.items()})
def predict():
    L=['left','right','short'];B=L+['jac','matches']
    X={'length':L,'lexical':B,'mini':B+['mini'],'e5':B+['e5'],'subject':B+['same'],'subject_mini':B+['same','mini'],'subject_e5':B+['same','e5']}
    rows=[];coeff=[]
    for a in ['raw','event','atom']:
        pairs=[p for h in DEV+TEST for p in examples(h,a)]
        table(OUT/f'{a}_pairs.csv',pairs)
        train=[p for p in pairs if p['h'] in DEV]
        for y in ('prefix','joint'):
            for model,cols in X.items():
                def xy(rs):
                    return np.array([[1.,*(r[c] for c in cols)] for r in rs]),np.array([r[y] for r in rs])
                u,t=xy(train)
                w=np.linalg.lstsq(u,t,rcond=None)[0]
                for col,c in zip(['bias']+cols,w):
                    coeff.append(dict(arm=a,target=y,model=model,x=col,coef=c,n_train=len(t)))
                for (h,),rs in group(pairs,'h').items():
                    if h in DEV:continue
                    V,z=xy(rs);mse=np.mean((V@w-z)**2)
                    rows.append(dict(h=h,arm=a,target=y,model=model,n=len(z),mean=z.mean(),mse=mse))
    final=[]
    for (a,y),g in group(rows,'arm target').items():
        glob={m:{r['h']:r['mse'] for r in s} for (m,),s in group(g,'model').items()}
        for (m,),s in group(g,'model').items():
            b='subject' if m.startswith('subject_') else 'lexical'
            ci=boot([glob[b][h]-glob[m][h] for h in TEST])
            final.append(dict(arm=a,target=y,model=m,n=sum(r['n'] for r in s),mean=np.mean([r['mean'] for r in s]),
                   mse=np.mean([r['mse'] for r in s]),base=b,reduction=ci['mean'],lo=ci['lo'],hi=ci['hi'],wins=ci['wins']))
    table(OUT/'prediction_hist.csv',rows);table(OUT/'prediction.csv',final);table(OUT/'coef.csv',coeff)
if __name__=='__main__':
    assert tags('5 June 2022')=={'time'}
    assert {'modality','role','negation','quantity'}<=tags('Her sister would not take two.')
    log('zlib',zlib.ZLIB_RUNTIME_VERSION)
    screening();log('screen 23 done')
    predict();log('screen 24 done')
