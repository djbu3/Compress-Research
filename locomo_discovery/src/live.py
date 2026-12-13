"""Live one-question warm benchmark. No offline scores or annotation access."""
from neural import *
from policies import exchange,shortlist,spread
from tokenizers import Tokenizer
def timed():
    enc=load('mini');e5=load('e5');ce=load('ce')
    tokenizer=Tokenizer.from_file('/model/tokenizer.json')
    start=now();rs=[];loaders=[]
    forward(enc,['warm up']);forward(e5,['warm up']);forward(ce,[('warm up','here')],True)
    for job in sys.argv[1:]:
        for path in sorted(Path('jobs',job).glob('*.json')):
            d,p,digest=prep(path);qs=d['qs'];h=d['h']
            for arm,it in d['arms'].items():
                if arm not in ['raw','event_all','atom_all','B1_F','JG_F','event_density1000','event_diverse3000']:continue
                x=it['records'];n=len(x);t0=now()
                idx=invindex(x);g=groups(x,'pair');peer=[set() for _ in x];pairs=[visible(x,t,'pair') for t in g]
                for j,u in enumerate(g):
                    for a in u:
                        if len(u)>1:peer[a].add(j)
                costs=np.array([len(tokenizer.encode(i+'\n',add_special_tokens=False)) for i in x])
                elapsed=now()-t0
                # These are actual persisted vectors for this endpoint, independent of the queries.
                mini=np.load(p/'mini.npz');e=np.load(p/'e5.npz')
                ms=mini[arm+'__one'].astype('f');es=e[arm+'__one'].astype('f')
                mp=mini[arm+'__pair'].astype('f') if arm+'__pair' in mini else None
                loaders.append(dict(h=h,arm=arm,lexical_and_lengths_s=elapsed,n=n))
                rr=['bm25','mini_hy','e5_spread','ce_hy32','lexlift10','lexlift32','hylift32','single96']
                if mp is not None:rr+=['pair96','ce_pair']
                for j in sorted(range(len(qs)),key=lambda a:sha('time/'+str(a)))[:20]:
                    for name in sorted(rr,key=lambda a:sha(str(j)+a)):
                        q=qs[j];begin=now();charge=0;ct=0;qcost=0
                        if name in ('pair96','ce_pair'):
                            query,u=forward(enc,[q]);qcost=u['tokens'];pd=query@mp.T
                            pool=order(pd)[0,:(96 if name=='pair96' else 32)]
                            score,stats=forward(ce,[(q,pairs[t]) for t in pool],True)
                            charge=len(pool);ct=stats['tokens'];y=-1e4+pd*.01;y[0,pool]=score[:,0]
                            ix=list(dict.fromkeys(i for k in order(y)[0] for i in g[k]))
                        else:
                            b=lexical(idx,[q])
                            if name=='bm25' or name.startswith('lex'):y=b
                            else:
                                is_e=name.startswith('e5')
                                query,u=forward(e5 if is_e else enc,[('query: ' if is_e else '')+q]);qcost=u['tokens']
                                y=norm(query@(es if is_e else ms).T)+norm(b)
                                if is_e:y=spread(x,y)
                            if name not in ['bm25','mini_hy','e5_spread']:
                                w=96 if name=='single96' else 10 if name.endswith('10') else 32
                                pool=order(y)[0,:w];pg=sorted(set().union(*(peer[i] for i in pool))) if 'lift' in name else []
                                inp=[(q,x[i]) for i in pool]+[(q,pairs[i]) for i in pg]
                                score,stats=forward(ce,inp,True);ct=stats['tokens'];charge=len(inp)
                                s=np.full((1,n),-1e4,'f');s[0,pool]=score[:len(pool),0]
                                if pg:
                                    z=np.full((1,len(g)),-1e4,'f');z[0,pg]=score[len(pool):,0]
                                    y=exchange(x,s,z,pool[None,:],y,'lift')
                                else:y=shortlist(s,pool[None,:],y)
                            ix=order(y)[0]
                        k=int(np.searchsorted(costs[ix].cumsum(),256,side='right'))
                        payload=''.join(x[i]+'\n' for i in ix[:k])
                        elapsed=now()-begin
                        assert len(tokenizer.encode(payload,add_special_tokens=False))<=256
                        rs.append(dict(h=h,arm=arm,rule=name,qid=j,ms=elapsed*1000,query_tokens=qcost,ce_count=charge,ce_tokens=ct,payload=sha(payload)))
                log(job,h,arm,len(rs),now()-start)
                table('live_'+sys.argv[1]+'.csv',rs);table('loads_'+sys.argv[1]+'.csv',loaders)
    log('WALL',now()-start)
if __name__=='__main__':timed()
