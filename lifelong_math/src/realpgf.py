from envstudy import *
from pgf import *
def study():
    cases=[];skips=[]
    for h in TEST:
        for a in ['raw','event','atom']:
            s=endpoints(h,a);x=s['records'];numer=collections.Counter();price=[memory.tokens(t+'\n') for t in x];day=spans.dates(x)
            for enc in ['mini','e5']:
                z=np.load(D/'emb/test'/h/(enc+'.npz'));rank=spans.order(z['Q']@z[('raw' if a=='raw' else a+'_all')+'__one'].astype('f').T)
                for q,kind,cat,k,paths,atoms in reviewed(s):
                    if kind!='positive':continue
                    if len(paths)!=1 or any(len(pos)!=1 or neg for pos,neg in atoms.values()):
                        if enc=='mini':numer['exclude']+=1
                        continue
                    req=set(itertools.chain(*(pos[0] for pos,neg in atoms.values())))
                    meta,vals=risks(rank[q].tolist(),req,day,price)
                    cases.append(dict(h=h,arm=a,encoder=enc,qid=q,**flatten(meta,vals)))
                    if enc=='mini':numer['accept']+=1
            skips.append(dict(h=h,arm=a,n=numer['accept'],skipped=numer['exclude']))
        log(h,len(cases))
    table('tables/prefix_costs.csv',cases);table('tables/prefix_eligibility.csv',skips)
    out=[]
    for (a,enc),g in group(cases,'arm encoder').items():
        for stratum,group0 in [('all',g),('one',[r for r in g if r['r']==1]),('shared requirement',[r for r in g if r['r']>r['d']]),('all distinct',[r for r in g if 1<r['r']==r['d']])]:
            by=group(group0,'h')
            if not group0:continue
            for cut in CUTS:
                v={k:np.array([100*np.mean([j[k+'_'+cut] for j in y]) for y in by.values()]) for k in ['independent','shared','background','survival','forced']}
                diff=v['shared']-v['independent']
                out.append(dict(arm=a,encoder=enc,stratum=stratum,cut=cut,questions=len(group0),**{k:np.mean(u) for k,u in v.items()},**boot(diff)))
    table('tables/prefix_summary.csv',out)
if __name__=='__main__':study()
