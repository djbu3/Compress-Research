"""Input/output integrity and masked evidence review packets. Use cached results only."""
from lib9 import *
from views import variants
from grading import norm,keys
import hashlib,random
def hashx(s):return hashlib.sha256(s.encode()).hexdigest()
def cache():
    if Path('cache').is_dir():
        c={str(f.relative_to('cache').with_suffix('')):read(f) for f in sorted(Path('cache').glob('*/*.json'))}
        dump('results/inference.json.gz',c)
    return read('results/inference.json.gz')
def score():
    p=read('prompts.json');w=read('writers.json')
    c=cache();g=read('natural/locked.json')
    assert g==keys()
    memory={};used=set()
    for i,h in w.items():
        memory[i]=variants(h,i.endswith('n'))
        for m in ['atom','event','graph','journal']:
            k=m+'/'+i;z=c[k];used.add(k)
            assert hashx(z['prompt'])==z['sha'] and p[m] in z['prompt'] and '\n'.join(h) in z['prompt']
            assert cost(z['prompt'].encode())==z['inputs']
            memory[i][m]=z['text']
    data=[];audit=[]
    for i,r in read('incoming.json').items():
        key=r['prefix'];gold=g[i]
        for m,v in memory[key].items():
            k='resolve/'+i+'_'+m;z=c[k];used.add(k)
            text='\n'.join([v]+r['extra'])
            assert hashx(z['prompt'])==z['sha'] and p['resolve'] in z['prompt']
            assert 'Earlier memory\n'+text+'\nIncoming turn\n'+r['turn'] in z['prompt']
            assert cost(z['prompt'].encode())==z['inputs']
            pred=norm(z['text'])
            old=c.get(m+'/'+key,{})
            b=text.encode()
            ismain=m not in ['flip','digit'] and not m.startswith('del')
            row=dict(id=i,panel=gold['panel'],method=m,base=int(ismain),include=gold['include'],
                     prediction=z['text'].strip(),gold=gold['target'],strict=int(pred in gold['strict']),
                     hit=int(pred in gold['accept']),unknown=int(pred=='unknown'),
                     literal=int(any(' '+u+' ' in ' '+norm(text)+' ' for u in gold['accept'])),
                     bytes=len(b),zlib=len(zlib.compress(b,9)),tokens=cost(b),
                     writer_in=old.get('inputs',0),writer_out=old.get('outputs',0),
                     writer_ms=1e3*old.get('batch_s',0)/old.get('batch_n',1),
                     reader_in=z['inputs'],reader_out=z['outputs'],reader_ms=1e3*z['batch_s']/z['batch_n'],
                     reader_logp=avg(z['logp']))
            data.append(row)
            # All eight methods for twelve original turns; every second dialogue plus a hard challenge subset.
            if ismain and ((i.endswith('n') and int(i[1:3])%2==0) or
                (i.startswith('d') and i.endswith('b') and int(i[1:3])%4==0)):
                audit.append([i,m,text])
    assert set(c)==used
    random.Random(80911).shuffle(audit)
    dump('natural/audit_inputs.json',[dict(code=n,id=i,memory=text) for n,(i,m,text) in enumerate(audit)])
    dump('results/audit_map.json',[(i,m) for i,m,text in audit])
    table('results/text.csv',data)
    print('cache',len(used),'finish',Counter(z['finish'] for z in c.values()),'calls by stage',Counter(k.split('/')[0] for k in c))
    main=[x for x in data if x['base']]
    res=[]
    for (panel,m),A in group(main,'panel method').items():
        a=[x for x in A if x['include']]
        d=dict(panel=panel,method=m,n=len(a),hits=sum(x['hit'] for x in a),strict_all=sum(x['strict'] for x in A),
               all_n=len(A),hit_no_literal=sum(x['hit']*(1-x['literal']) for x in a),
               both=sum(all(x['hit'] for x in a if x['id'].startswith(f'p{i:02}')) for i in range(1,13)) if panel=='pairs' else None,
               **means(a,'hit unknown literal bytes zlib tokens writer_in writer_out writer_ms reader_in reader_out reader_ms'))
        res.append(d);print(panel,m,d['hits'],d['both'],*(round(d[k]) for k in 'tokens bytes zlib'.split()))
    table('results/text_summary.csv',res)
    table('results/inference_cost.csv',[dict(stage=k,n=len(a),inputs=sum(x['inputs'] for x in a),outputs=sum(x['outputs'] for x in a),
                 elapsed=sum(x['batch_s']/x['batch_n'] for x in a)) for k in ['atom','event','graph','journal','resolve']
                 for a in [[z for t,z in c.items() if t.startswith(k+'/')]]])
if __name__=='__main__':score()
