"""End-to-end archive integrity, panel alignment, segmentation, and scoring consistency."""
from metrics import *
from costing import csvrows
import math
def locks():
    for p in ['decision_lock.sha256','mid/lock.sha256','subsets/lock.sha256']:
        for line in Path(p).read_text().splitlines():
            h,path=line.split(maxsplit=1);assert h==sha(Path(path).read_bytes()),path
def main():
    locks()
    stats=collections.Counter()
    cuts=np.asarray(K+B)
    for c in MAIN+SPLIT['dev']:
        benchmark=read('audit/benchmark/'+c+'.json')
        refs=read('audit/sets/'+c+'.json')
        assert read('queries/'+c+'.json')==[r['question'] for r in benchmark]
        assert [q['benchmark'] for q in refs['panel']]==benchmark
        for q in refs['panel']:stats[q['kind']]+=1
        stats['alternative']+=sum(len(x['paths'])>1 for x in refs['panel'])
        assert refs['ref_sha256']==sha(Path('refs',c+'.txt').read_bytes())
        part=read('parts/'+c+'.json')
        assert read('tasks/'+c+'.json')==dict(records=part['records'],atoms=refs['atoms'])
        rank=Path('rank',c)
        m=read(rank/'manifest.json')
        assert m['queries_hash']==sha(Path('queries',c+'.json').read_bytes())
        seen=set()
        for s,v,r,x in zip(read('states/'+c+'.json'),part['rows'],m['states'],rows(c,'auto'),strict=True):
            assert s['key']==r['key']==v['key']==x['key']
            assert s['digest']==r['digest']==v['digest']==x['digest']==sha(s['memory'].encode())
            stats['states']+=1;stats['run_'+s['run']]+=1
            if r['endpoint']:
                data=(rank/(s['key'].replace('/','-')+'.index')).read_bytes()
                assert len(data)==r['total_bytes']==16+len(s['memory'].encode())+772*r['n']
                assert sha(data)==r['hash'];stats['endpoint']+=1
            if s['arm'].endswith('_B') or s['run']=='policy':
                assert r['tokens']<=1000;stats['cap']+=1
            stats['logical_queries']+=len(benchmark)
            if r['index'] not in seen:
                seen.add(r['index'])
                z=np.load(rank/(str(r['index'])+'.npz'))
                a=z['order'];assert a.shape==(len(benchmark),len(v['ids']))
                assert np.all(np.sort(a,axis=1)==np.arange(a.shape[1])[None,:])
                assert np.all(np.diff(z['stops'],axis=1)>=0) and np.all(z['spend']<=B)
                stats['unique_queries']+=len(a)
            qs={q['qid'] for q in refs['panel'] if qualify(q,s['session'])}
            assert qs=={q['q'] for q in x['results']}
            stats['scored_queries']+=len(qs)
        reviewed={x['key']:x for x in rows(c,'review')}
        stats['reviewed_states']+=len(reviewed)
        if c in MAIN:
            assert len(reviewed)==6
            for sub in rows(c,'sample'):
                allqs={q['q']:q for q in reviewed[sub['key']]['results']}
                assert len(sub['results'])==24 and all(allqs[q['q']]==q for q in sub['results'])
                stats['audit_cases']+=len(sub['results'])
            for x in reviewed.values():
                assert len(x['results'])==sum(q['kind']!='excluded' for q in refs['panel'])
        for q in refs['panel']:
            if q['kind']=='negative' and not qualify(q,len(read('audit/source/'+c+'.json'))):stats['no_foil']+=1
    assert (stats['states'],stats['endpoint'],stats['reviewed_states'],stats['audit_cases'])==(1706,101,119,1008)
    assert (stats['positive'],stats['negative'],stats['excluded'],stats['no_foil'])==(1354,446,186,2)
    for mode in ['review','auto']:
        ag=csvrows('tables/'+mode+'/aggregate.csv')
        for r in ag:
            assert int(r['n'])==sum(int(r[k]) for k in ['complete','retrieval_loss','distorted','missing'])
            assert int(r['complete'])+int(r['retrieval_loss'])==int(r['stored'])+int(r['rescued'])
            if r['rate']:assert 0<=float(r['rate'])<=float(r['fractional'])+1e-6<=100.00001
        core=csvrows('tables/'+mode+'/main.csv')
        assert len(core)==66 and all(r['n']=='1001' and r['conversations']=='7' for r in core)
    assert len(csvrows('tables/auto/session.csv'))==1706*len(METRICS)
    assert len(csvrows('tables/auto/history.csv'))==1634
    assert len(csvrows('tables/storage.csv'))==1706
    assert len(csvrows('tables/subsets.csv'))==168
    assert len(csvrows('tables/adjacent.csv'))==159*6*len(METRICS)
    assert len(csvrows('tables/causal.csv'))==11
    print(json.dumps(stats,indent=2))
    print('PASS')
if __name__=='__main__':main()
