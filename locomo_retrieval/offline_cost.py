"""Report actual offline GPU interval totals and reuse across all fixed states."""
from metrics import *
from labels import verdict
def run(convs):
    stats=[]
    times={r['c']:r for r in map(json.loads,Path('decisions/times.jsonl').read_text().splitlines())}
    hashes=set()
    for c in convs:
        nli=read('screen/'+c+'.json')
        assert nli['scores_sha256']==sha(Path('screen/'+c+'.npz').read_bytes())
        a=times[c];t=Path('decisions',c+'.jsonl');assert a['digest']==sha(t.read_bytes())
        part=read('parts/'+c+'.json');ref=read('audit/sets/'+c+'.json')
        mat=np.load('screen/'+c+'.npz')['p']
        assert mat.shape==(len(ref['atoms']),len(part['records']),3) and np.allclose(mat.sum(2),1)
        cache=collections.Counter()
        ids=[r['ids'] for r in part['rows']]
        def ordered(g,seq):
            last=-1
            for v in g:
                try:last=seq.index(v,last+1)
                except ValueError:return False
            return True
        # All classified groups were actually co-located. Count state appearances once per prompt per state.
        masks=[set(row) for row in ids]
        spans={};repeats=0
        for line in t.open():
            x=json.loads(line);pair=tuple(x['group'])
            if pair not in spans:
                need=set(pair)
                spans[pair]=sum(1 for mask,row in zip(masks,ids) if need<=mask and (len(pair)==1 or ordered(pair,row)))
            repeats+=spans[pair]
            assert spans[pair]>=1
            assert x['key'] not in hashes;hashes.add(x['key'])
            assert verdict(x['p'])==x['v']
            cache[x['v']]+=1;cache['tokens']+=x['in_tokens'];cache['prefix']+=x['cached'] or 0
            cache[str(len(pair))]+=1
        assert a['num_in']==cache['tokens'] and a['prefix']==cache['prefix'] and a['new']==sum(cache[k] for k in ('E','C','N'))
        stats.append(dict(conv=c,atoms=len(ref['atoms']),unique_records=len(part['records']),states=len(ids),
             text_combinations=sum(len(set(row)) for row in ids)*len(ref['atoms']),
             nli_pairs=nli['pairs'],nli_tokens=nli['tokens'],nli_padded=nli['padded'],nli_s=nli['elapsed'],
             audit_sim_s=read('similarity/'+c+'.json')['seconds'],nominations_s=read('candidates/'+c+'.stats')['seconds'],
             singles=cache['1'],pairs=cache['2'],triples=cache['3'],
             prompts=a['new'],state_applications=repeats,additional_uses=repeats-a['new'],tokens=a['num_in'],prefix=a['prefix'],
             outputs=a['new'],E=cache['E'],N=cache['N'],C=cache['C'],classification_s=a['elapsed']))
    total={k:sum(s[k] for s in stats) for k in stats[0] if k!='conv'}
    print(json.dumps(total,indent=2))
    if len(convs)==10:table('tables/offline.csv',stats+[dict(conv='Total',**total)])
if __name__=='__main__':run(sys.argv[1:] or SPLIT['dev']+MAIN)
