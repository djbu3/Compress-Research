"""Offline evaluation. No embedding, construction, generation, or re-ranking."""
from support import *
import numpy as np,collections,itertools,sys,gzip
K=[1,3,5,10,20]
B=[64,128,256,512,1000]
METRICS=['full']+['k'+str(k) for k in K]+['b'+str(b) for b in B]
def clauses(q,h):
    return [g['atoms'] for g in q['paths'] if g['first']<=h]
def qualify(q,h):
    if q['kind']=='excluded' or q['first']>h:return False
    if q['kind']=='negative' and str(q['benchmark'].get('adversarial_answer','')).strip().lower() in ('not mentioned','no information available',''):return False
    return True
def compare(paths,when,limit):
    """An OR across complete evidence routes. Codes: E complete, C conflict, M missing."""
    def assess(path):
        n=sum(when[a][0]<=limit and when[a][1]>limit for a in path)
        conflict=sum(when[a][1]<=limit for a in path)
        supported=all(when[a][0]<=limit for a in path)
        return n/len(path),-conflict,supported
    vals=[assess(p) for p in paths]
    frac,clean,_=max(vals)
    code='E' if frac==1 else ('C' if any(v[1] for v in vals) else 'M')
    return code,round(frac,6),int(any(v[2] for v in vals)),int(any(v[1] for v in vals))
def manual(c,ref,part,sample=False):
    data=collections.defaultdict(dict);all_ids=set()
    for folder in ['checks'] if sample else ['checks','extended']:
        key=read(folder+'/keys/'+c+'.json');labels=read(folder+'/'+c+'/manual.json')
        assert key['ref_hash']==ref['ref_sha256']
        assert all_ids.isdisjoint(key['atoms']);all_ids.update(key['atoms'])
        assert set(key['arms'])==set(labels)
        facts=Path(folder,c,'facts.txt').read_text().splitlines()
        assert facts==[f"{j} {ref['atoms'][a]}" for j,a in enumerate(key['atoms'],1)]
        for k,tag in key['arms'].items():
            data.setdefault(tag,{})
            row=next(s for s in part['rows'] if s['key']==tag)
            text=Path(folder,c,k+'.txt').read_text().splitlines()
            assert text==[f"{i} {part['records'][rid]}" for i,rid in enumerate(row['ids'],1)]
            for i,v in labels[k].items():
                a=key['atoms'][int(i)-1]
                assert all(0<n<=len(text) for g in v['yes']+v['conflict'] for n in g)
                data[tag][a]=(v['yes'],v['conflict'])
    if not sample:assert all_ids==set(range(len(ref['atoms'])))
    assert len(data)==6
    return data
def automated(c,ref,part):
    from labels import verdict
    path=Path('decisions/'+c+'.jsonl')
    task=read('tasks/'+c+'.json');assert task['atoms']==ref['atoms'] and task['records']==part['records']
    cand=read('candidates/'+c+'.json')
    assert cand['digest']==sha(Path('tasks',c+'.json').read_bytes())
    allowed={(a,tuple(group)) for a,groups in enumerate(cand['groups']) for group in groups}
    evidence=collections.defaultdict(list)
    total=collections.Counter()
    for line in path.open():
        r=json.loads(line);a=r['a'];group=tuple(r['group'])
        allowed.remove((a,group))
        assert len(r['p'])==3 and abs(sum(r['p'])-1)<1e-4 and r['v']==verdict(r['p'])
        total[r['v']]+=1
        if r['v']!='N':evidence[group[0]].append((a,group,r['v']=='C'))
    assert not allowed,(c,len(allowed))
    print(c,'automated',total)
    return evidence
def map_witness(ids,evidence):
    pos=collections.defaultdict(list)
    for i,k in enumerate(ids,1):pos[k].append(i)
    hits=collections.defaultdict(lambda:([],[]))
    for k in pos:
        for a,g,neg in evidence.get(k,[]):
            if all(z in pos for z in g):
                for pp in itertools.product(*(pos[z] for z in g)):
                    if all(i<j for i,j in zip(pp,pp[1:])):hits[a][neg].append(list(pp))
    return hits
def score_at(q,paths,hits,ordering,bounds,kcost,bspent):
    # Each joint witness is usable only when its final required member has been retrieved.
    rank={int(r)+1:i for i,r in enumerate(ordering,1)}
    inf=len(rank)+1
    def first(groups):return min((max(rank[j] for j in g) for g in groups),default=inf)
    keys=set(itertools.chain.from_iterable(paths));when={a:tuple(first(g) for g in hits.get(a,([],[]))) for a in keys}
    lengths=[len(rank)]+[min(len(rank),k) for k in K]+[int(z) for z in bounds]
    checks=[compare(paths,when,m) for m in lengths]
    status=''.join(row[0] for row in checks)
    return dict(q=q['qid'],kind=q['kind'],category=q['benchmark']['category'],first=q['first'],routes=paths,
           status=status,fraction=[z[1] for z in checks],positive=''.join(str(z[2]) for z in checks),conflict=''.join(str(z[3]) for z in checks),
           k_tokens=kcost.tolist(),b_tokens=bspent.tolist(),b_counts=bounds.tolist(),
           start={str(a):[x if x<inf else None for x in loc] for a,loc in sorted(when.items())})
def evaluate(c,mode):
    start=timer()
    ref=read('audit/sets/'+c+'.json');part=read('parts/'+c+'.json')
    rankdir=Path('rank',c);methods=read(rankdir/'manifest.json')['states']
    sampled={q['q'] for q in read('checks/keys/'+c+'.json')['items']} if Path('checks/keys/'+c+'.json').exists() else set()
    if mode=='review' and c in read('assets/split_manifest.json')['dev']:
        from reading import supplemental
        ev=supplemental(c,ref,part)
    elif mode=='auto':ev=automated(c,ref,part)
    else:ev=manual(c,ref,part,sample=mode=='sample')
    dst=Path('scores',mode);dst.mkdir(exist_ok=True,parents=True)
    temporary=dst/(c+'.tmp')
    stats=collections.Counter()
    with gzip.open(temporary,'wt',compresslevel=3) as fd:
        for row,m in zip(part['rows'],methods,strict=True):
            assert m['key']==row['key'] and m['digest']==row['digest']
            if mode!='auto' and row['key'] not in ev:continue
            z=np.load(rankdir/(str(m['index'])+'.npz'));order=z['order'];bounds=z['stops'];kcost=z['kcost'];spent=z['spend']
            hits=ev[row['key']] if mode!='auto' else map_witness(row['ids'],ev)
            rec=dict(key=row['key'],digest=row['digest'],index=m['index'],session=row['session'],endpoint=m['endpoint'],
                     evidence=hits,results=[])
            for q in ref['panel']:
                i=q['qid']
                if mode=='sample' and i not in sampled:continue
                if not qualify(q,row['session']):continue
                rec['results'].append(score_at(q,clauses(q,row['session']),hits,order[i],bounds[i],kcost[i],spent[i]))
                stats[q['kind']]+=1
            fd.write(json.dumps(rec,separators=(',',':'))+'\n');stats['states']+=1
    temporary.replace(dst/(c+'.jsonl.gz'))
    print(c,mode,stats,round((timer()-start)*1e-9,3))
def rows(c,mode='auto'):
    with gzip.open('scores/'+mode+'/'+c+'.jsonl.gz','rt') as f:
        for s in f:yield json.loads(s)
if __name__=='__main__':
    for c in sys.argv[2:]:evaluate(c,sys.argv[1])
