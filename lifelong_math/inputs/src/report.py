from common import *
from optional import rows
from judge import cases
from spans import dates
from functools import lru_cache
P=Path('tables/report')
def f(r,k):return float(r[k])
def summarize():
    sources=['main_test','match_ext_test','rag_test','limit_limit','caps_test']
    scores={};index={};data=[];allrows=[]
    for folder in sources:
        for row in readcsv(Path('tables',folder,'summary.csv')):
            a,r=row['arm'],row['rank'];k=a,r,row['kind'],row['cut']
            if k not in scores:scores[k]=row;index[a,r]=folder
            else:assert abs(float(scores[k]['rate'])-float(row['rate']))<1e-5
        for row in readcsv(Path('tables',folder,'scores.csv')):
            if row['kind']=='positive' and index[row['arm'],row['rank']]==folder:allrows.append(row)
    table(P/'scores.csv',scores.values());table(P/'positive_histories.csv',allrows)
    # Writer work, verification and query service costs are different axes.
    cost={}
    for row in readcsv(BASE/'tables/cost.csv'):
        if row['cohort']=='comparison':
            cost[row['arm']]=dict(gen=int(row['gen']),verify=int(row['ver']),gen_tokens=int(row['gen_in'])+int(row['gen_out']),ver_tokens=int(row['ver_in'])+int(row['ver_out']),maint=int(row['maintenance']),per_update=float(row['maintenance'])/202,gen_s=float(row['generation_s']),verify_s=float(row['verification_s']))
    for m in ['event','atom']:
        w=[read(q) for h in TEST for q in Path('writers2',m,'conv-'+h).glob('*.json')]
        t=sum(i['inputs']+i['outputs'] for i in w)
        cost[m]=dict(gen=len(w),verify=0,gen_tokens=t,ver_tokens=0,maint=t,per_update=t/len(w),gen_s=sum(i['batch_s']/i['batch_n'] for i in w),verify_s=0)
    table(P/'maintenance.csv',[dict(arm=k,**v) for k,v in cost.items()])
    latency={}
    for (arm,r),g in group(readcsv('live_test.csv')+readcsv('live_archive.csv'),'arm rule').items():
        ms=[float(j['ms']) for j in g]
        a='raw_all' if arm=='raw' else arm
        latency[a,r]=dict(arm=a,rank=r,n=len(ms),median=np.median(ms),p95=np.percentile(ms,95),mean=np.mean(ms),query_tokens=np.mean([int(v['query_tokens']) for v in g]),pairs=np.mean([int(v['ce_count']) for v in g]),ce_tokens=np.mean([int(v['ce_tokens']) for v in g]))
    table(P/'live.csv',latency.values())
    for (a,r),folder in index.items():
        x=scores[a,r,'positive','b256'];base=a if a in cost else a.split('_')[0]
        result=dict(arm=a,rank=r,folder=folder,tokens=f(x,'tokens'),body=f(x,'body'),key=f(x,'key'),bytes=f(x,'deployed'),maintenance=cost[base]['per_update'],ce=f(x,'ce'),**{c:f(scores[a,r,'positive',c],'rate') for c in CUTS})
        result['stored_per_1k']=1000*result['full']/result['tokens'];result['retrieved_per_1k']=1000*result['b256']/result['tokens']
        data.append(result)
    table(P/'systems.csv',data)
    def frontier(name,rs,low,high):
        v=np.array([[s[t] for t in low]+[-s[t] for t in high] for s in rs])
        keep=[r for i,r in enumerate(rs) if not ((v<=v[i]+1e-8).all(1)&(v<v[i]-1e-8).any(1)).any()]
        table(P/(name+'.csv'),sorted(keep,key=lambda x:x['tokens']))
    for label,low in [('text',['tokens']),('bytes',['bytes']),('compute',['bytes','tokens','maintenance','ce'])]:
        frontier('frontier_'+label,data,low,['full','b256'])
    timed=[dict(**d,ms=latency[d['arm'],d['rank']]['median']) for d in data if (d['arm'],d['rank']) in latency]
    frontier('frontier_live',timed,['tokens','bytes','maintenance','ms'],['full','b256'])
    frontier('frontier_steady',timed,['bytes','ms'],['full','b256'])
    log('configurations',len(data))
    return index,allrows
def paired(allrows):
    q={(r['arm'],r['rank'],r['cut'],r['h']):float(r['rate']) for r in allrows}
    raw='raw_all';c='ce_lift';l='lexpair32';g='mini_hy';e='event_all';a='atom_all';m='mini'
    compare=[(raw,c,raw,t) for t in ['ce_max','ce_pair','ce_hy32','single96','pair96',l,'e5_spread','rawrag_rerank']]+[(raw,l,raw,t) for t in ['bm_pair','ce_lex32','pair96','lexlift32',m,'single96','lexlift10']]+[(raw,'hylift10',raw,'ce_hy32'),(raw,'lexlift10',raw,'ce_lex32'),(raw,'bm_pair',raw,'bm25'),(raw,'e5_spread',raw,'e5_hy'),(raw,'ce_hy32','B1_F','ce_hy32'),(raw,l,'B1_F',l),(a,'pair96',e,'pair96'),(a,'pair96','JG_F','pair96'),(e,'pair96','B1_F','pair96'),(e,'ce_hy32','B1_F','ce_hy32'),(e,m,'B1_F',m),(e,m,'JG_F',m),(a,m,'JG_F',m),(raw,l,a,'pair96')]
    for cap in [1000,1500,3000,6000]:
        method='density' if cap==1000 else 'diverse';x=e.split('_')[0]+'_'+method+str(cap)
        compare.extend((x,g,y,g) for y in ['event_'+n+str(cap) for n in ['fifo','old','detail','random','density','diverse'] if n!=method]+[t+'_'+method+str(cap) for t in ['atom','raw']])
    for b in ['B1p_B','B1_B','JG_B']:
        for z in [g,'ce_hy32']:compare.append(('event_density1000',z,b,z))
    wins=[];rng=np.random.default_rng(17);sample=rng.integers(0,len(TEST),(20000,len(TEST)));sign=np.array(list(itertools.product([-1,1],repeat=len(TEST))))
    for x,r,y,t in compare:
        for cut in CUTS:
            delta=np.array([q[x,r,cut,h]-q[y,t,cut,h] for h in TEST])
            lo,hi=np.percentile(delta[sample].mean(1),[2.5,97.5]);diff=np.mean(delta)
            wins.append(dict(left=x+'/'+r,right=y+'/'+t,cut=cut,delta=diff,lo=lo,hi=hi,wins=sum(delta>1e-8),ties=sum(abs(delta)<=1e-8),sign_p=np.mean(abs(sign@delta)>=abs(delta.sum())-1e-8),**{'h'+h:v for h,v in zip(TEST,delta)}))
    table(P/'paired.csv',wins)
def pathways():
    rs=[];swaps=[];trace=[];live=group(readcsv('live_archive.csv'),'h rule')
    for h in TEST:
        obj=read(f'snap/{h}/raw_all.json');x=obj['records'];d=dates(x)
        methods={r:rows(source,h,'raw_all',r) for r,source in [('bm_pair','main_test'),('mini','main_test'),('ce_hy32','main_test'),('ce_lift','main_test'),('ce_max','main_test'),('pair96','match_ext_test'),('single96','match_ext_test'),('lexpair32','match_ext_test')]}
        for r in ['lexpair32','bm_pair']:
            for z in live[h,r]:
                j=int(z['qid'])
                if j not in methods[r]:continue
                rec=methods[r][j];ix=rec[-1][:rec[6][6]]
                trace.append(dict(h=h,q=j,rank=r,match=int(sha(''.join(x[i]+'\n' for i in ix))==z['payload'])))
        for j,kind,cat,first,paths,ev in cases(obj):
            if kind!='positive':continue
            sets=[]
            for route in paths:
                if any(ev[t][1] for t in route):continue
                for choice in itertools.product(*(ev[t][0] for t in route)):
                    sets.append(sorted(set(itertools.chain(*choice))))
            label='missing' if not sets else 'one' if min(map(len,sets))==1 else 'adjacent' if any(len(g)==2 and g[1]==g[0]+1 and d[g[0]]==d[g[1]] for g in sets) else 'same_day' if any(len(set(d[i] for i in g))==1 for g in sets) else 'multi_day'
            rec=dict(h=h,q=j,first=first,cat=cat,pattern=label)
            for rule,states in methods.items():
                rec[rule]=int(states[j][4][7]=='E')
            rs.append(rec)
        for m in ['event','atom']:
            for t in sorted(Path('writers2',m,'conv-'+h).glob('*.json')):
                w=read(t);swaps.append(dict(arm=m,h=h,step=int(t.stem),inputs=w['inputs'],outputs=w['outputs'],cached=w['cached'],finish=w['reason'],share_s=w['batch_s']/w['batch_n']))
    table(P/'writer.csv',swaps);table(P/'profile.csv',rs);table(P/'payloads.csv',trace)
    log('different payloads',sum(1-r['match'] for r in trace),len(trace))
    for key in ['pattern','cat']:
        table(P/(key+'.csv'),[dict(group=v,n=len(g),**{r:100*np.mean([i[r] for i in g]) for r in methods}) for (v,),g in group(rs,key).items()])
if __name__=='__main__':
    index,rows1=summarize();paired(rows1);pathways()
