"""Regrade stored ranked deliveries from the authorized private archive."""
from envstudy import *
from codec import decode,restore
def run():
    scores=readcsv(D/'tables/report/systems.csv')
    lookup={(row['arm'],row['rank']):row for row in scores}
    pairs={('B1p_B','mini'):(813,9.88,5.99),('event_density1000','mini_hy'):(998,14.99,14.03),('B1_F','mini'):(6912,53.51,38.57),('event_all','pair96'):(5711,64.98,51.76),('atom_all','pair96'):(10495,80.14,60.28),('JG_F','mini'):(14071,63.66,31.78),('raw_all','lexpair32'):(17907,99.54,63.08)}
    grid=set(pairs)
    for a in ['B1p_B','B1_B','B1_F','JG_B','JG_F','event_density1000','event_all','atom_all','raw_all']:
        for r in ['bm25','mini','mini_hy','e5','ce_hy32','ce_lex32','lexpair32','pair96','ce_lift']:
            if (a,r) in lookup:grid.add((a,r))
    out=[];checks=[]
    for a,r in sorted(grid):
        x=lookup[a,r];t=[];u=[];b=[];w=[]
        for h in TEST:
            s=state(h,a);info=reviewed(s)
            assert s['tokens']==memory.tokens(s['memory'])
            t.append(s['tokens']);b.append(s['text_bytes'])
            if a=='raw_all':
                stream=restore((D/'deployment'/h/'switch.z').read_bytes())[0]
                assert memory.plain(decode(stream))==state(h,'raw')['memory']
                u.append(memory.tokens(stream));w.append((D/'deployment'/h/'switch.z').stat().st_size)
            else:u.append(t[-1]);w.append(b[-1])
            old=gzrows(D/'tables'/x['folder']/'audit'/h/a/(r+'.jsonl.gz'))
            assert len(old)==len(info)
            perm={row[0]:np.array(row[-1],int) for row in old}
            states=judge.answers(info,perm,np.array([memory.tokens(s+'\n') for s in s['records']]))
            for z,y in zip(states,old):
                assert z[0]==y[0] and z[4]==y[4] and z[6:8]==tuple(y[6:8]),(h,a,r,z[0])
            for v in judge.summarize(states,dict(h=h,arm=a,rank=r)):
                if v['kind']=='positive':out.append(v)
        xx=[s for s in out if (s['arm'],s['rank'])==(a,r)]
        result={cut:np.mean([s['rate'] for s in xx if s['cut']==cut]) for cut in CUTS}
        assert all(abs(result[k]-float(x[k]))<1e-6 for k in CUTS)
        if (a,r) in pairs:assert pairs[a,r]==(round(np.mean(u)),round(result['full'],2),round(result['b256'],2))
        checks.append(dict(arm=a,rank=r,headline=int((a,r) in pairs),text=np.mean(t),alt_text=np.mean(u),body=np.mean(b),wire_body=np.mean(w),key=float(x['key']),deploy=float(x['bytes']),maintenance=float(x['maintenance']),ce=float(x['ce']),**result))
        log(a,r,round(result['full'],3),round(result['b256'],3))
    table('tables/prior.csv',checks);table('tables/prior_by_history.csv',out)
if __name__=='__main__':run()
