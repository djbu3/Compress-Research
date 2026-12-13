"""Exploratory analyses only, after comparing fixed rankers. No new model calls."""
from compare import *
import compare,policies
from optional import rows
def precise(score,idx,tail):
    y=np.full(tail.shape,-1e4,dtype='f8')+tail.astype('f8')*.01
    a=np.arange(len(idx))[:,None]
    assert (score[a,idx]>-1e3).all()
    y[a,idx]=score[a,idx]
    return y
def scar(x,doc,den):
    # One-hop selective threshold from SCAR. The emitted order is our adaptation.
    n=len(x);d=dates(x);ls=[]
    for seed,y in zip(order(den),den):
        pool={}
        for i in seed[:5]:
            pool[i]=1
            for j in [i-1,i+1]:
                if 0<=j<n and d[i]==d[j] and y[j]-.1*(1-doc[i]@doc[j])>.8*y[i]:pool[j]=1
        ls.append(list(pool))
    return np.array([t+sorted(set(range(n))-set(t)) for t in ls]),list(map(len,ls))
def views(x,qs,arm,c,subset=None,short=False,blind=False):
    a='raw__';z=c['mini'];v=c['ce'];size=len(x)
    doc=z[a+'one'].astype('f');den=z['Q']@doc.T
    ords,lim=scar(x,doc,den)
    yield 'scar_mini',ords,z[a+'one'].nbytes,0,lim
    for e in ['mini','e5']:
        q=c[e]['Q'];y=c[e][a+'one'];o,l=scar(x,y.astype('f'),q@y.astype('f').T)
        if e=='e5':yield 'scar_e5',o,y.nbytes,0,l
    d=dates(x);g=groups(x,'pair');pool=v[a+'ltop']
    lex=lexical(invindex([visible(x,k,'pair') for k in g]),qs)
    bm=lexical(invindex(x),qs)
    ranks=order(shortlist(v[a+'pair'],pool,lex))
    for mode in ['both','first','second','best','distinct']:
        out=[];limits=[]
        for row,b in zip(ranks,bm):
            seq=[];seen=set();later=[]
            for e in row:
                k=g[e];u=d[k[0]]
                if mode=='both':seq.extend(k)
                elif mode=='first':seq.append(k[0])
                elif mode=='second':seq.append(k[-1])
                elif mode=='best':seq.append(max(k,key=lambda i:b[i]))
                elif u not in seen:seq.extend(k);seen.add(u)
                else:later.extend(k)
            r=list(dict.fromkeys(seq+later))
            limits.append(len(r));out.append(r+sorted(set(range(size))-set(r)))
        yield mode,np.array(out),0,32,limits
    yield 'exact_tail_both',flatten(order(precise(v[a+'pair'],pool,lex)),g,size),0,32,None
    hy=norm(den)+norm(bm)
    for width in [8,16,32]:
        idx=v[a+'hy'][:,:width]
        yield 'exact_tail_hy'+str(width),order(precise(v[a+'one'],idx,hy)),z[a+'one'].nbytes,width,None
    before=policies.shortlist;policies.shortlist=precise
    y=exchange(x,v[a+'one'],v[a+'pair'],v[a+'hy'],hy,'lift')
    policies.shortlist=before
    yield 'exact_tail_lift',order(y),z[a+'one'].nbytes,32+np.mean([len({e for i in row for e in (i-1,i) if 0<=e<len(x)-1 and d[e]==d[e+1]}) for row in v[a+'hy']]),None
def analyze():
    compare.variants=views;run('ext_test','test','mechanism','raw',None)
    # Profile only fully admitted positive cases. Use the frozen witness layout.
    rec=readcsv('tables/report/profile.csv');side=[]
    for h in TEST:
        d=dates(read(f'snap/{h}/raw_all.json')['records'])
        for r in ['both','first','second','best','distinct','exact_tail_both']:
            result=rows('mechanism_ext_test',h,'raw_all',r)
            for t in rec:
                if t['h']!=h:continue
                j=int(t['q']);v=result[j];ix=v[-1][:v[6][6]]
                if r=='both':assert (v[4][7]=='E')==bool(int(t['lexpair32']))
                side.append(dict(h=h,q=j,rule=r,pattern=t['pattern'],ok=int(v[4][7]=='E'),distinct=len(set(d[i] for i in ix)),returned=len(ix)))
    table('tables/report/counterfactual.csv',side)
    out=[]
    for (rule,),data in group(side,'rule').items():
        p=group(data,'pattern')
        out.append(dict(rule=rule,dates=np.mean([z['distinct'] for z in data]),count=np.mean([z['returned'] for z in data]),**{k:100*np.mean([z['ok'] for z in g]) for (k,),g in p.items()}))
    table('tables/report/endpoint.csv',out)
if __name__=='__main__':analyze()
