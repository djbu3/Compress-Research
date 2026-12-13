from compare import *
import random
arms=[('raw_all','ce_lift'),('raw_all','ce_hy32'),('raw_all','ce_pair'),('event_density1000','mini_hy')]
def prep():
    for h in TEST:
        snap=read(f'snap/{h}/raw_all.json')
        ref=read(BASE/'audit/sets'/f'conv-{h}.json');items=[r for r in ref['panel'] if r['kind']=='positive']
        pick=sorted(items,key=lambda i:sha(f"17/audit/{h}/{i['qid']}"))[:10];cards={}
        for name,rule in arms:
            x=read(f'snap/{h}/{name}.json')['records']
            qs=read(f'jobs/test/{h}.json')['qs'];z=dict(np.load(f'emb/test/{h}/mini.npz'))
            if name=='raw_all':
                a='raw__';c=dict(np.load(f'emb/test/{h}/ce.npz'))
                hy=norm(z['Q']@z[a+'one'].astype('f').T)+norm(lexical(invindex(x),qs))
                if rule=='ce_lift':r=order(exchange(x,c[a+'one'],c[a+'pair'],c[a+'hy'],hy,'lift'))
                elif rule=='ce_hy32':r=order(shortlist(c[a+'one'],c[a+'hy'],hy))
                else:r=flatten(order(shortlist(c[a+'pair'],c[a+'pairtop'],z['Q']@z[a+'pair'].astype('f').T)),groups(x,'pair'),len(x))
            else:
                row=read(f'snap/{h}/event_all.json')['records']
                sub={t:i for i,t in enumerate(row)}
                den=z['Q']@z['event_all__one'][[sub[t] for t in x]].astype('f').T
                r=order(norm(den)+norm(lexical(invindex(x),qs)))
            cost=np.array([memory.tokens(y+'\n') for y in x])
            for it in pick:
                j=it['qid'];ids=r[j];n=np.searchsorted(cost[ids].cumsum(),256,side='right')
                k=tuple(sorted(ids[:n].tolist()))
                p=' OR '.join(' + '.join(ref['atoms'][t] for t in g['atoms']) for g in it['paths'])
                txt='\n'.join(x[i] for i in k)
                cards.setdefault((j,p,txt),[]).append([name,rule,k])
        rng=random.Random(17+int(h));v=list(cards);rng.shuffle(v);root=Path('reread',h);root.mkdir(exist_ok=True,parents=True)
        (root/'cards.txt').write_text(''.join(f'\n#{i+1}. NEED {p}\n{t}\n' for i,(q,p,t) in enumerate(v)))
        emit('hidden/'+h+'.json',[[q,cards[q,p,t]] for q,p,t in v]);log(h,len(v))
def verify():
    out=[]
    for h in TEST:
        keys=read('hidden/'+h+'.json');verdict=''.join(Path('reread',h,'labels.txt').read_text().split())
        assert set(verdict)<=set('EMC') and len(verdict)==len(keys),(h,len(keys),len(verdict))
        for k,(q,methods) in enumerate(keys):
            for a,r,idx in methods:
                folder='main_test' if a=='raw_all' else 'caps_test'
                with gzip.open(f'tables/{folder}/audit/{h}/{a}/{r}.jsonl.gz','rt') as f:row=next(x for x in map(json.loads,f) if x[0]==q)
                assert sorted(row[-1][:row[6][6]])==idx
                out.append(dict(h=h,q=q,card=k+1,arm=a,rank=r,initial=row[4][7],second=verdict[k]))
    table('reread/checks.csv',out)
    rs=[]
    for (r,),items in group(out,'rank').items():
        counts=collections.Counter((v['initial']=='E',v['second']=='E') for v in items)
        rs.append(dict(rank=r,n=len(items),both=counts[True,True],initial_only=counts[True,False],second_only=counts[False,True],neither=counts[False,False]))
    table('reread/summary.csv',rs)
if __name__=='__main__':(prep if sys.argv[1]=='prep' else verify)()
