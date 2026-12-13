from journal import make_post
from service import *
from gold import accept
from build import cache,unique
import hashlib
def run():
    c=cache('small');K=read('lookup.json');X=read('contexts.json')
    queries=read('post.json')
    D,M=make_post(lambda key:c['read/'+key]['text'],X,K,queries)
    assert set(D)=={k[5:] for k in c if k.startswith('post/')}
    assert len(M)==576 and queries==read('data/post.json')
    g=read('data/gold.json');P=read('results/packets.json.gz');I=read('queries.json')
    data=[]
    for r in M:
        i=r['id'];m=r['method'];key=r['key']
        k=K[i][m];msg=D[key];z=c['post/'+key]
        assert msg in z['prompt'] and z['sha']==hashlib.sha256(z['prompt'].encode()).hexdigest()
        # Reconstruct each materialized history from exact stored bytes, independently of remote worker.
        name=dict(raw='raw',event='event',versions='factor',unified='joint')[m]
        b=bytes.fromhex(P[i[:3]][name])
        base=inspect(b);obs=I[i]['turn']
        result=c['read/'+k]['text'];x,status=change_state(b,obs,result)
        upd=split(x)[1];assert int(bool(upd))==r['accepted']
        patch=upd[-1] if upd else None
        view=deliver(base,obs,patch,r['policy'])
        assert msg=='Earlier memory\n'+view+'\nNew request\n'+queries[i][int(r['query']=='new')]
        if r['policy']=='both' and r['accepted']:assert inspect(x)==view
        # Store a separate extension with one sequence tag, including all and only material present.
        if r['policy']=='patch':
            ext=['p',patch[:3]] if patch else None
        elif r['policy']=='append' or not patch:ext=['t',obs]
        else:ext=['b',obs,patch[:3]]
        delta=0 if ext is None else len(pack('P',ext))+5
        _,value,_,cit=response(z['text']);mode=response(z['text'])[0]
        old=r['query']=='old'
        good=mode=='READ' and accept(value,g[i]['targets' if old else 'replacements'])
        path=any(set(w)<=set(cit) for w in g[i]['paths']) if old else max(refs(base),default=-1)+1 in cit
        data.append(dict(**r,answer=z['text'],correct=int(good),with_cites=int(good and path and set(cit)<=set(refs(view))),bytes=len(b)+delta,append_bytes=delta,original_journal_bytes=len(x)-len(b),
                         reader_in=z['inputs'],reader_out=z['outputs'],decoded=cost(view.encode())))
    table('results/readback.csv',data)
    S=[];paired={}
    for (m,p),t in group(data,'method policy').items():
        by=group(t,'id');assert len(t)==48 and set(by)=={(j,) for j in queries}
        assert all(sorted(v['query'] for v in u)==['new','old'] for u in by.values())
        paired[m,p]=[int(all(x['correct'] for x in v)) for _,v in sorted(by.items())]
        S.append(dict(method=m,policy=p,commits=sum(x['accepted'] for x in t)//2,
            old=sum(x['correct'] for x in t if x['query']=='old'),new=sum(x['correct'] for x in t if x['query']=='new'),
            both=sum(paired[m,p]),cited=sum(all(x['with_cites'] for x in v) for v in by.values()),**means(t,'bytes append_bytes original_journal_bytes decoded reader_in reader_out')))
    for r in S:
        m=r['method'];r.update(interval(np.array(paired[m,r['policy']])-paired[m,'append']))
        print(m,r['policy'],r['commits'],r['old'],r['new'],r['both'],r['cited'])
    table('results/readback_summary.csv',S)
if __name__=='__main__':run()
