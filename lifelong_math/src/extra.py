"""Check the two additional searches containing prior maxima without redefining the freeze."""
from envstudy import *
def run():
    g=[]
    for r in readcsv(D/'tables/report/systems.csv'):
        a=r['arm'];rank=r['rank']
        if rank not in ('single96','e5_joint') or a not in ('B1_F','JG_F','atom_all','raw_all','event_all'):continue
        hist=[]
        for h in TEST:
            s=state(h,a)
            panel=gzrows(D/'tables'/r['folder']/'audit'/h/a/(rank+'.jsonl.gz'))
            m={v[0]:np.array(v[-1],int) for v in panel}
            judge2=judge.answers(reviewed(s),m,np.array([memory.tokens(t+'\n') for t in s['records']]))
            assert len(panel)==len(judge2) and all(x[0]==y[0] and x[4]==y[4] and x[6:8]==tuple(y[6:8]) for x,y in zip(judge2,panel))
            hist.append(np.mean([[v=='E' for v in t[4]] for t in judge2 if t[1]=='positive'],axis=0)*100)
        assert np.allclose(np.mean(hist,axis=0),[float(r[k]) for k in CUTS],rtol=0,atol=1e-8)
        print(a,rank,r['b256']);g.append(r)
    assert len(g)==10
    table('tables/extra.csv',g)
if __name__=='__main__':run()
