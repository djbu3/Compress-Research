"""Post hoc retrieval intervention. Replay event-only entries in each mixed rank order, retaining the same token budget."""
from views import *
from search import added,rerank,dense
ARMS='E1-50 E2-50 E2A-50 E3-50 E4-50 E5-50 E5R-50 Graph-50 Long-50 Mass-50 Prop-50 Absent-50 Joint'.split()
def main():
    out=[]
    for h in TEST:
        lookup=added(h,'all')
        base=records(h,'E0');cost=np.array([memory.tokens(v+'\n') for v in base]);info=cases(h,'E0',base)
        ed=trace(h,'E0')
        for mode in ['pair','dense']:
            source={r[0]:r for r in gzread(f'out/{mode}/{h}/E0.gz')[1:] if r[1]=='positive'}
            for k in ARMS:
                x=records(h,k)
                mp=np.full(len(x),-1);n=m=0
                for d,e in zip(trace(h,k),ed,strict=True):
                    a=len(memory.passages(memory.unpack(d['delta'])));b=len(memory.passages(memory.unpack(e['delta'])))
                    assert x[n:n+b]==base[m:m+b]
                    mp[n:n+b]=np.arange(m,m+b);n+=a;m+=b
                assert n==len(x) and m==len(base)
                rank=rerank(h,x,lookup)[0] if mode=='pair' else dense(h,x)[0]
                mapped=mp[rank];only=mapped[mapped>=0].reshape(len(rank),len(base))
                # Suppress extra records after ranking, then refill with original events.
                z=judge.answers(info,only,cost)
                mixed=gzread(f'out/{mode}/{h}/{k}.gz')[1:]
                for a,u in zip(z,mixed,strict=True):
                    if a[1]!='positive':continue
                    q=a[0];assert u[0]==q and u[-1]==rank[q,:len(u[-1])].tolist()
                    b=source[q];selected=u[-1][:u[6][6]]
                    replaced=sum(memory.tokens(x[i]+'\n') for i in selected if mp[i]<0)
                    out.append(dict(mode=mode,h=h,k=k,q=q,F0=b[4][0],F=u[4][0],base=b[4][7],mixed=u[4][7],filtered=a[4][7],extras=replaced))
        log(h,len(out))
    table('tables/displacement.csv',out);stats=[]
    for (mode,k),v in group(out,'mode k').items():
        loss=[u for u in v if u['base']=='E' and u['mixed']!='E'];gain=[u for u in v if u['base']!='E' and u['mixed']=='E']
        def mean(field):return np.mean([pct([u[field]=='E' for u in vv]) for vv in group(v,'h').values()])
        stats.append(dict(mode=mode,k=k,base=mean('base'),filtered=mean('filtered'),mixed=mean('mixed'),extras=avg(v,'extras'),gains=len(gain),losses=len(loss),recovered=sum(u['filtered']=='E' for u in loss),lost_no_extra=sum(u['extras']==0 for u in loss),gain_no_extra=sum(u['extras']==0 for u in gain),new_full=sum(u['F0']!='E' and u['F']=='E' for u in v),delivered=sum(u['F0']!='E' and u['F']=='E' and u['mixed']=='E' for u in v)))
    table('tables/intervention.csv',stats)
if __name__=='__main__':main()
