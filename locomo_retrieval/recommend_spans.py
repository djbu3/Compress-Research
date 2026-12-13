"""Offline semantic audit candidate generation. No original questions, IDs, answers, search ranks, or labels."""
from support import *
import sys,numpy as np,re,math,collections
def spansim(c):
    import retrieve
    task=read('tasks/'+c+'.json')
    begin=timer()
    items=task['records']+task['atoms']
    order=sorted(range(len(items)),key=lambda j:len(items[j]));arr=np.empty((len(items),384),np.float32)
    for pos in range(0,len(items),32):
        batch=order[pos:pos+32];arr[batch]=retrieve.enc([items[k] for k in batch])
    n=len(task['records']);scores=arr[n:]@arr[:n].T
    folder=Path('similarity');folder.mkdir(exist_ok=True)
    np.save(folder/(c+'.npy'),scores)
    emit(folder/(c+'.json'),dict(task=sha(Path('tasks',c+'.json').read_bytes()),seconds=(timer()-begin)*1e-9,n=len(items)))
    print(c,len(items),(timer()-begin)*1e-9)
if __name__=='__main__' and sys.argv[1]=='sim':
    import retrieve
    retrieve.init()
    for c in sys.argv[2:]:spansim(c)
STOP=set('of on to from and the a an as or for than in was were is it been he she his her they their its that this at had did before after with by about saw has have when how who said reported back then wants he him them two would if do what got some are may during get going first only recently last not'.split())
def terms(t):
    def stem(w):
        if w.endswith('ies') and len(w)>5:return w[:-3]+'y'
        if w.endswith('ing') and len(w)>5:return w[:-3]
        if w.endswith('ed') and len(w)>4:return w[:-2]
        if w.endswith('s') and len(w)>3:return w[:-1]
        return w
    return set(stem(w) for w in re.findall('[a-z]+|[0-9]+',t.lower()) if w not in STOP)
def lexical(r,a):
    r=[terms(s) for s in r];a=[terms(s) for s in a]
    w=collections.Counter(k for t in r for k in t)
    words={k:i for i,k in enumerate(sorted(set(w)|set().union(*a)))}
    z=np.zeros((len(r),len(words)),np.float32);y=np.zeros((len(a),len(words)),np.float32)
    for j,row in enumerate(r):
        for k in row:z[j,words[k]]=1
    for j,row in enumerate(a):
        for k in row:y[j,words[k]]=max(0.15,min(5,math.log((len(r)+1)/(w[k]+1))))
        y[j]/=max(1,y[j].sum())
    return y@z.T
def generate(c):
    from segment import count
    t0=timer()
    data=read('tasks/'+c+'.json');records=data['records'];atoms=data['atoms']
    part=read('parts/'+c+'.json')
    assert records==part['records']
    dig=sha(Path('tasks',c+'.json').read_bytes())
    assert read('similarity/'+c+'.json')['task']==read('screen/'+c+'.json')['digest']==dig
    nli=np.load('screen/'+c+'.npz')['p']
    sim=np.load('similarity/'+c+'.npy')
    lex=lexical(records,atoms);en=nli[:,:,1]
    assert en.shape==sim.shape==lex.shape
    # Score all observed passages in the history, including those that would never rank in a query.
    # Select only for review. Never infer a positive, negative or conflict from this score.
    base=.54*sim+.25*lex+.21*en
    content=.67*sim+.33*lex
    ends={};snapshots=[]
    for row in part['rows']:
        if row['run'] in ('raw','eval','dev','pilot'):
            ends[row['arm']]=row['ids']
        if row['run'] not in ('paired','policy','failed'):snapshots.append(row['ids'])
    raw=ends['raw']
    stamp=re.compile(r'^\d{1,2} [A-Za-z]+,? \d{4}\b')
    dates=[m.group() if (m:=stamp.match(s)) else '-' for s in records]
    all_pairs=[];stats=collections.Counter()
    # All these tuples occurred together in one actual state, in the stored order.
    for j,a in enumerate(atoms):
        s=base[j];r=content[j]
        pick=set(s.argsort()[::-1][:9].tolist())|set(r.argsort()[::-1][:5].tolist())
        pick.update(int(v) for v in en[j].argsort()[::-1][:4] if sim[j,v]>=.20)
        pick.update(int(v) for v in s.argsort()[::-1][:40] if s[v]>=.46 or r[v]>=.54 or en[j,v]>=.88 and sim[j,v]>=.3)
        groups=set()
        for arm,ids in ends.items():
            if not ids:continue
            idx=np.asarray(ids);idxs=np.argsort(-s[idx],kind='stable');top=idxs[:3]
            for pos in top[:2]:
                i=ids[pos]
                if s[i]>=.22 or arm=='raw':pick.add(i)
            pos=top[0];i=ids[pos]
            if len(top)>1:
                u,v=sorted([top[0],top[1]])
                if s[i]>.25 and s[ids[top[1]]]>.24 and (dates[ids[u]]==dates[ids[v]] or arm=='B1p_B' or v-u<5):
                    groups.add(tuple(dict.fromkeys([ids[u],ids[v]])))
            if arm=='raw':
                for p in top[:2]:
                    if p>0 and dates[ids[p-1]]==dates[ids[p]]:groups.add((ids[p-1],ids[p]))
                    if p==pos and p+1<len(ids) and dates[ids[p+1]]==dates[ids[p]]:groups.add((ids[p],ids[p+1]))
                window=tuple(ids[z] for z in range(max(0,pos-1),min(pos+2,len(ids))) if dates[ids[z]]==dates[i])
                if len(window)>2:groups.add(window)
            elif s[i]>.28:
                near=tuple(ids[z] for z in range(max(0,pos-1),min(pos+2,len(ids))) if dates[ids[z]]==dates[i] or arm=='B1p_B')
                if 1<len(near) and (arm=='B1p_B' or s[i]<.65):groups.add(near)
        # Include high-scoring prefix-specific lines as well.
        for ids in snapshots:
            if not ids:continue
            i=ids[int(s[ids].argmax())]
            if s[i]>=.4:pick.add(i)
        groups={g for g in groups if len(set(g))==len(g) and len(g)>1}
        for i in pick:groups.add((i,))
        groups=sorted(groups,key=lambda g:(len(g),g))
        all_pairs.append(groups)
        for g in groups:
            stats[len(g)]+=1;stats['tokens']+=sum(part['units'][k] for k in g)
    emit('candidates/'+c+'.json',dict(digest=dig,groups=all_pairs))
    emit('candidates/'+c+'.stats',dict(counts=stats,seconds=(timer()-t0)*1e-9))
    print(c,len(atoms),stats,len([1 for gs in all_pairs for _ in gs]),'groups',round((timer()-t0)*1e-9,2),'s')
if __name__=='__main__' and sys.argv[1]=='make':
    for c in sys.argv[2:]:generate(c)
