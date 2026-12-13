"""Uniform serialization accounting, identical codec applies to each text."""
from replay import *
from codec import snapshot_bytes,restore as decode
def payloads(h,n):
    if n=='switch':yield decode((D/'deployment'/h/'switch.z').read_bytes())[0]
    elif '-' in n:
        a,p,c=n.split('-')
        for seed in (range(101,113) if p in ['cluster','random'] else [0]):
            yield construct(h,a,int(c),p,seed)[-1]['state']
    else:yield state(h,n)['memory']
def run():
    t=readcsv('tables/frontiers.csv')
    data=[]
    for name, in group(t,'name'):
        for h in TEST:
            for seed,text in enumerate(payloads(h,name)):
                buf=snapshot_bytes(text)
                assert decode(buf)==(text,b'')
                data.append(dict(name=name,h=h,seed=seed+101 if '-cluster-' in name or '-random-' in name else 0,tokens=memory.tokens(text),utf8=len(text.encode()),wire=len(buf),sha=sha(text)))
    table('tables/payloads.csv',data)
    pool=group(data,'name')
    for i,r in enumerate(t):
        g=pool[(r['name'],)]
        v={k:np.mean([x[k] for x in g]) for k in ('tokens','utf8','wire')}
        assert abs(v['tokens']-float(r['tokens']))<1e-5
        assert abs(v['wire' if r['name']=='switch' else 'utf8']-float(r['body']))<1e-5
        r.update(utf8=v['utf8'],wire=v['wire'],wire_plus_keys=v['wire']+float(r['key']),utf8_plus_keys=v['utf8']+float(r['key']))
    for n,cols in [('wire',['wire_plus_keys']),('plain',['utf8_plus_keys']),('all',['tokens','wire_plus_keys','writer','ce','dense_query'])]:
        a=np.array([[float(r[k]) for k in cols]+[-float(r['full']),-float(r['b256'])] for r in t])
        for i,row in enumerate(a):t[i]['front_'+n]=int(not np.any(np.all(a<=row+1e-7,axis=1)&np.any(a<row-1e-7,axis=1)))
    table('tables/matched_frontiers.csv',t)
    print(len(t),len(data),sum(i['front_all'] for i in t))
if __name__=='__main__':run()
