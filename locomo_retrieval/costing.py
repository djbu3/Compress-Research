"""Metadata, storage, prompt, generation, verification, indexing and search costs."""
from metrics import *
def csvrows(p):return list(csv.DictReader(open(p)))
def pct(g,k,q):return float(np.percentile([r[k] for r in g if r[k]!=None],q)) if any(r[k]!=None for r in g) else None
def collect():
    records=[];lat=[];conv=[];all_deploy=True
    for c in MAIN+SPLIT['dev']:
        indexed=Path('deployment/'+c+'.csv')
        if not indexed.exists():all_deploy=False
        deploy={r['key']:r for r in csvrows(indexed)} if indexed.exists() else {}
        charges={r['key']:r for r in read('charges/'+c+'.json')}
        qtimes=csvrows('deployment/'+c+'_queries.csv') if indexed.exists() else []
        durations=collections.defaultdict(list)
        for m in read('rank/'+c+'/manifest.json')['states']:
            key=m['key'];run,arm,num=key.split('/');ch=charges[key]
            cohort=run if run!='raw' else 'comparison' if c in MAIN else 'dev' if c!='conv-41' else 'raw41'
            cohort='comparison' if run=='eval' else cohort
            shared=ch['shared']
            assert m['digest']==ch['digest']
            assert m['total_bytes']==m['text_bytes']+m['meta_bytes']+m['key_bytes']
            x=deploy.get(key,{})
            d=dict(conv=c,cohort=cohort,run=run,arm=arm,key=key,session=int(num),
              **{k:m[k] for k in ('endpoint','tokens','text_tokens','text_bytes','n','key_bytes','meta_bytes','total_bytes','pack_us')},
              **{k:ch[k] for k in ('gen','ver','gen_in','gen_out','ver_in','ver_out','generation_s','verification_s','signature_s','update_s','shared')},
              maintenance=sum(ch[k] for k in ('gen_in','gen_out','ver_in','ver_out')),new_vectors=int(x['new_vectors']) if x else None,
              reindex_s=float(x['update_s']) if x else None,load_ms=float(x['load_ms']) if x.get('load_ms') else None,
              query50_ms=None,query95_ms=None,rank50_ms=None,rank95_ms=None)
            if m['endpoint']:
                calls=[q for q in qtimes if q['key']==key]
                for r in calls:
                    timing=dict(**{k:d[k] for k in ('conv','cohort','run','arm','key')},qid=r['qid'],**{j:float(r[j]) for j in ['total_ms','encode_ms','search_ms']})
                    lat.append(timing);durations[key].append(timing)
                if not calls:
                    p=np.load(Path('rank',c,str(m['index'])+'.npz'))
                    encs=read('rank/'+c+'/manifest.json')['encode_us']
                    for i,t in enumerate(p['us']):
                        timing=dict(**{k:d[k] for k in ('conv','cohort','run','arm','key')},qid=i,total_ms=(float(t)+encs[i])/1000,encode_ms=encs[i]/1000,search_ms=float(t)/1000)
                        lat.append(timing);durations[key].append(timing)
                for t in (50,95):
                    d['query'+str(t)+'_ms']=pct(durations[key],'total_ms',t)
                    d['rank'+str(t)+'_ms']=pct(durations[key],'search_ms',t)
            records.append(d)
    core=['tokens','text_tokens','text_bytes','n','key_bytes','meta_bytes','total_bytes','load_ms']
    summary=[]
    for keys,groups,dest in [(['cohort','arm'],records,summary),(['cohort','arm','conv'],records,conv)]:
        for by,g in grouped(groups,keys):
            last=[r for r in g if r['endpoint']]
            times=[t for t in lat if all(t[k]==v for k,v in by.items())]
            d=dict(**by,n_histories=len(last),updates=len(g))
            for k in core:d[k]=avg(last,k)
            for k in ['gen','ver','gen_in','gen_out','ver_in','ver_out','maintenance','generation_s','verification_s','signature_s','shared','reindex_s','new_vectors']:
                d[k]=sum(r[k] for r in g if r[k] is not None) if any(r[k]!=None for r in g) else None
            d['maintenance_per_update']=d['maintenance']/len(g)
            d['index_per_update_ms']=avg(g,'reindex_s')*1000 if avg(g,'reindex_s') is not None else None
            d['index_latency95_ms']=pct(g,'reindex_s',95)*1000 if avg(g,'reindex_s') is not None else None
            for t in (50,95):
                d['construct'+str(t)+'_s']=pct(g,'update_s',t)
                for name,column in [('query','total_ms'),('rank','search_ms'),('enc','encode_ms')]:d[name+str(t)+'_ms']=pct(times,column,t)
            d['query_n']=len(times);dest.append(d)
    table('tables/storage.csv',records);table('tables/cost.csv',summary);table('tables/cost_per_conv.csv',conv)
    print('live replay completed',all_deploy)
    for r in summary:
        if r['cohort']=='comparison':
            print(r['arm'],*[round(r[k],2) if r[k]!=None else '-' for k in ['tokens','text_tokens','total_bytes','maintenance_per_update','index_per_update_ms','query50_ms','query95_ms']])
    return summary
if __name__=='__main__':collect()
