from retrieval import *
from setup10 import histories
import resource,sys
def cache(task):
    p=f'results/{task}.json.gz'
    if Path(task).is_dir():
        records={str(f.relative_to(task).with_suffix('')):read(f) for f in sorted(Path(task).glob('*/*.json'))}
        dump(p,records)
    return read(p)
def base():
    c=cache('write');H=histories();I=read('inputs.json');assert len(c)==len(H)*3
    a={};S=[];failed={};size=[];packets={}
    for i,h in H.items():
        g={}
        for m in ['atom','event','updates']:
            z=c[m+'/'+i]
            assert I[i] in z['prompt'] and hashlib.sha256(z['prompt'].encode()).hexdigest()==z['sha']
            g[m]=z['text'].strip()
            S.append(dict(id=i,method=m,**{k:z[k] for k in ['inputs','outputs','finish']},ms=1000*z['batch_s']/z['batch_n']))
        src,bad=build(h,g);failed[i]=bad;xx={}
        for m,(k,v) in src.items():
            start=now();b=pack(k,v);elapsed=now()-start;start=now()
            kind,x=unpack(b);lat=now()-start;assert k==kind and x==v
            xx[m]=b
            size.append(dict(id=i,method=m,bytes=len(b),plain=len(pack(k,v,'plain')),zlib=len(pack(k,v,'z')),storage_tokens=cost((k+enc(v).decode()).encode()),pack_us=elapsed*1e6,unpack_us=lat*1e6))
        a[i]=decode(xx['joint'])|decode(xx['atom'])|decode(xx['event'])
        assert decode(xx['joint'])==decode(xx['joint_plain'])
        assert a[i]['raw']==source(h)
        packets[i]={k:v.hex() for k,v in xx.items()}
    dump('results/packets.json.gz',packets);dump('results/rejected.json',failed);table('results/storage.csv',size);table('results/writer.csv',S)
    print('Rejected lines',sum(map(len,failed.values())),Counter(x['finish'] for x in S))
    return a
def assemble(a,live):
    Q=read('queries.json')
    if live:ce=Encoder();t=now();R={}
    else:R=read('results/ranks.json.gz')
    calls={};lookup={};stats=[];report=[]
    for i,o in Q.items():
        d=a[o['history']];q=o['turn']
        if live:R[i]={k:retrieval(d[k],q,ce) for k in ['raw','event','atom','versions']}
        st=now();v=contexts(d,q,R[i])
        for k,x in R[i].items():
            stats.append(dict(id=i,method=k,**{w:x[w] for w in ['bm_us','ce_us','ce_n','ce_tokens']}))
        lookup[i]={}
        for m,(rep,s) in v.items():
            u='Earlier memory\n'+s+'\nNew request\n'+q;key=unique(u)
            if cost(u.encode())>3100:raise ValueError((i,m,cost(u.encode())))
            assert calls.setdefault(key,u)==u;lookup[i][m]=key
            report.append(dict(id=i,method=m,packet=rep,tokens=cost(s.encode()),key=key))
    if live:dump('results/ranks.json.gz',R);print('retrieval wall',now()-t,'rss',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    dump('contexts.json',calls);dump('lookup.json',lookup);table('results/retrieval.csv',stats);table('results/context.csv',report)
    print(len(report),len(calls),'max',max(z['tokens'] for z in report))
if __name__=='__main__':
    if 'cached' in sys.argv:
        a={i:decode(bytes.fromhex(v['joint']))|decode(bytes.fromhex(v['atom']))|decode(bytes.fromhex(v['event'])) for i,v in read('results/packets.json.gz').items()}
    else:a=base()
    assemble(a,'live' in sys.argv)
