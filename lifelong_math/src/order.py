from boolean import *
def intervention(order,part):
    count=collections.Counter();pairs=[]
    for k,i in enumerate(order):
        pairs.append((count[part[i]],k,i));count[part[i]]+=1
    return [x[-1] for x in sorted(pairs)]
def run_order():
    out=[]
    for h in TEST:
        dst=Path(f'tables/interleave/{h}.gz')
        if not dst.exists():
            result=[]
            old={(r['arm'],r['model'],int(r['q'])):r for r in readcsv(f'tables/boolean/{h}.csv') if r['method']=='session'}
            for a in ('raw','atom','event'):
                s=endpoints(h,a);info=reviewed(s);x=s['records']
                price=np.array([memory.tokens(t+'\n') for t in x])
                _,parent,days,*_=prepare(s);part=[days.index(days[j]) for j in parent]
                for m in ['mini','e5']:
                    z=np.load(D/'emb/test'/h/(m+'.npz'))
                    order=spans.order(z['Q']@z[('raw' if a=='raw' else a+'_all')+'__one'].astype('f').T)
                    rot=np.array([intervention(r,part) for r in order])
                    estimate=lambda ranks:{v[0]:[float(t=='E') for t in v[4]] for v in judge.answers(info,ranks,price)}
                    base=estimate(order);mod=estimate(rot)
                    for it in info:
                        q,kind,_,_,paths,atoms=it
                        if kind!='positive':continue
                        g=old[a,m,q];stratum='complex'
                        if int(g['simple']):
                            req=set(itertools.chain(*(u[0] for u,v in atoms.values())))
                            lead=set(rot[q][:len(set(part))])
                            stratum='leading' if req<=lead else 'other'
                        before=[float(g[k]) for k in CUTS];after=delivery(it,part,rot[q].tolist(),price,.5).tolist()
                        for p,i,j in [(1,base[q],mod[q]),(.5,before,after)]:
                            if stratum=='leading':assert np.all(np.array(i)<=np.array(j)+1e-8)
                            result.append(dict(h=h,arm=a,model=m,q=q,p=p,subset=stratum,initial=i,new=j))
            dumpgz(dst,result)
        out+=gzrows(dst);log(h,len(out))
    tab=[]
    for (a,m,p),r in group(out,'arm model p').items():
        for subset in ['all','leading','other','complex']:
            sub=r if subset=='all' else [v for v in r if v['subset']==subset]
            if not sub:continue
            for ix,k in enumerate(CUTS):
                x,y=[np.array([pct([v[key][ix] for v in g]) for g in group(sub,'h').values()]) for key in ('initial','new')]
                tab.append(dict(arm=a,model=m,p=p,subset=subset,cut=k,cases=len(sub),initial=np.mean(x),new=np.mean(y),**boot(y-x)))
    table('tables/interleave.csv',tab)
if __name__=='__main__':run_order()
