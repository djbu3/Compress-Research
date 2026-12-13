"""Logical model accounting and actual batch shares. Read only archived outputs."""
from views import *
from learn import labels,syn
from preserve import policies,tag
from blind_labels import readlab
def main():
    stats=[];rows=[]
    for pool in ['real','seed','control','adaptive','transfer']:
        true=pool=='real'
        jobs=read('gpu/jobs/'+pool+'.json')
        for channel in (['event','atom'] if true else ['event']):
            for arm in (['dev','test'] if true else [pool]):
                root=D if true else Path('gpu')
                files=sorted(f for h in (ids(arm) if true else [arm]) for f in (root/'writers2'/channel/('conv-'+h)).glob('*.json'))
                docs=[read(f) for f in files]
                stats.append(dict(source=arm,kind=channel,model='4B',calls=len(docs),inp=sum(d['inputs'] for d in docs),out=sum(d['outputs'] for d in docs),cached=sum(d['cached'] for d in docs),batch_share_s=sum(d['batch_s']/d['batch_n'] for d in docs),cut=sum(d['reason']!='stop' for d in docs),M='',E='',N=''))
        for chan in (['raw','atom'] if true else ['fact']):
            if not Path(f'gpu/labels/{pool}_{chan}.jsonl').exists():continue
            a=labels(pool,chan)
            keys={(s['id'],j) for s in jobs for j in range(len(s[{'raw':'turns','atom':'atom','fact':'facts'}[chan]]))}
            assert set(a)==keys
            for arm in (['dev','test'] if true else [pool]):
                docs=[r for r in a.values() if not true or r['id'].split('-')[0] in ids(arm)]
                stats.append(dict(source=arm,kind=chan+'Check',model='8B',calls=len(docs),inp=sum(d['n'] for d in docs),out=len(docs),cached=sum(d['cached'] for d in docs),batch_share_s=sum(d['batch_s']/d['batch_n'] for d in docs),cut=0,**{k:sum(d['y']==k for d in docs) for k in 'MEN'}))
        if not true:
            ss=syn(pool);lab=labels(pool,'fact')
            for s,task in zip(ss,jobs,strict=True):
                assert s['event']==task['event'] and s['facts']==task['facts'] and s['id']==task['id']
                for j,v in enumerate(s['facts']):
                    rows.append(dict(source=pool,id=s['id'],i=j,kind=v['kind'],omit=int(lab[s['id'],j]['y']=='M')))
    table('tables/work.csv',stats);table('tables/fact_labels.csv',rows)
    table('tables/type.csv',[dict(pool=p,kind=k,n=len(r),omits=sum(u['omit'] for u in r),percent=100*avg(r,'omit')) for (p,k),r in group(rows,'source kind').items()])
    s=[v for v in stats if v['source']=='test']
    per=[]
    for m,r in policies('all'):
        k=tag(m,r);ch=channels(k)
        z=[v for v in s if v['kind'] in ch or v['kind']==('rawCheck' if m=='E2' else 'atomCheck' if m=='E2A' else '')]
        ts=[t for h in TEST for t in trace(h,k)] if all(Path(f'traces/{h}/{k}.jsonl.gz').exists() for h in TEST) else []
        if not ts:continue
        used=sum(t['spent'] for t in ts);avail=sum(t['allowance'] or 0 for t in ts)
        def calc(col,net):return sum(x[col] for x in z if x['model']==net)/202
        def tok(net):return calc('inp',net)+calc('out',net)
        assert abs(tok('8B')-sum(t['verify_tokens'] for t in ts)/202)<1e-6
        model='E3' if m in ('MassRisk','Unpriced') else m
        f=Path(f'models/{model}.json')
        per.append(dict(method=k,gen=calc('calls','4B'),check=calc('calls','8B'),gen_tok=tok('4B'),check_tok=tok('8B'),gen_ms=1000*calc('batch_share_s','4B'),check_ms=1000*calc('batch_share_s','8B'),policy_ms=avg(ts,'ms'),spent=used,available=avail,fill=100*used/avail if avail else -1,selected=sum(len(t['selected']) for t in ts),shared_model_bytes=f.stat().st_size if f.exists() else 0))
    table('tables/maintenance.csv',per)
if __name__=='__main__':main()
