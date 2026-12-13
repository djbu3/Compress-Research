"""Post-hoc second reading of returned text alone. No source shortcuts. Balanced by observed completeness when possible."""
from metrics import *
root=Path('subsets')
def make(c):
    dest=root/c;dest.mkdir(parents=True,exist_ok=True)
    p=read('parts/'+c+'.json');atoms=read('audit/sets/'+c+'.json')['atoms']
    packets=[]
    for state in rows(c,'review'):
        key=state['key']
        row=next(r for r in p['rows'] if r['key']==key)
        z=np.load('rank/'+c+'/'+str(state['index'])+'.npz')
        order=z['order']
        for cut in ['k5','b256']:
            j=METRICS.index(cut)
            groups=collections.defaultdict(list)
            for q in state['results']:
                if q['kind']=='positive':groups[q['status'][j]=='E'].append(q)
            for g in groups.values():
                n=3-len(groups)
                for q in sorted(g,key=lambda x:sha(f"17/subset/{c}/{key}/{cut}/{x['q']}".encode()))[:n]:
                    i=q['q']
                    stop=5 if cut=='k5' else q['b_counts'][2]
                    text=[p['records'][row['ids'][t]] for t in order[i,:stop]]
                    paths=[' AND '.join(atoms[a] for a in route) for route in q['routes']]
                    s='\n  OR '.join(paths)+'\n'+'\n'.join('* '+r for r in text)
                    packets.append((sha(f"17/shuffle/{key}/{c}/{cut}/{i}".encode()),s,dict(conv=c,key=key,q=i,cut=cut,original=q['status'][j],population=len(g),in_sample=n,text_hash=sha(s.encode()))))
    packets.sort()
    assert len(packets)==24
    (dest/'packet.txt').write_text(''.join(f"\n[{i}] {s}\n" for i,(_,s,_) in enumerate(packets,1)))
    emit(root/'keys'/(c+'.json'),[dict(id=i,**r) for i,(_,s,r) in enumerate(packets,1)])
def check(c):
    items=read(root/'keys'/(c+'.json'))
    labels={}
    for line in (root/c/'labels.txt').read_text().splitlines():
        if not line.strip() or line.startswith('#'):continue
        i,v,note=line.split(maxsplit=2);i=int(i)
        assert i not in labels and v in ('E','M','C')
        labels[i]=(v,note)
    assert sorted(labels)==list(range(1,25))
    for item in items:
        v,note=labels[item['id']]
        item.update(second=v,note=note)
    print(c,'complete',len(items))
    return items
def summarize():
    data=[r for c in MAIN for r in check(c)]
    table('tables/subsets.csv',data)
    summary=[]
    for by,g in grouped(data,['cut']):
        for measure in ('unweighted','inv_sampling'):
            def w(r):return 1 if measure=='unweighted' else r['population']/r['in_sample']
            d=collections.Counter()
            for r in g:d[('E' if r['original']=='E' else 'X')+('E' if r['second']=='E' else 'X')]+=w(r)
            n=sum(d.values());assert n==84 if measure=='unweighted' else round(n)==6006
            po=(d['EE']+d['XX'])/n
            pe=((d['EE']+d['EX'])*(d['EE']+d['XE'])+(d['XX']+d['EX'])*(d['XX']+d['XE']))/n**2
            summary.append(dict(**by,measure=measure,n=n,agree=po*100,kappa=(po-pe)/(1-pe),**{k:d[k] for k in ('EE','EX','XE','XX')}))
    table('tables/subset_agreement.csv',summary)
if __name__=='__main__':
    if sys.argv[1]=='summary':summarize()
    else:
        for c in sys.argv[2:]:(make if sys.argv[1]=='make' else check)(c)
