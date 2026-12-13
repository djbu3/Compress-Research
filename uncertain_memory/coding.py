"""Exact combinatorial encoding of a ternary action vector with fixed population count."""
from math import comb,log2,ceil
from utils8 import *
from decisions import action
from worlds import synthetic
from external import make_messages
def width(n,m):return (comb(n,m)-1).bit_length()
def encode(v):
    n=len(v);sel=[i for i,z in enumerate(v) if z!=None];m=len(sel)
    rank=sum(comb(j,i+1) for i,j in enumerate(sel))
    bits=sum(v[j]<<i for i,j in enumerate(sel))
    code=((rank<<m |bits)<<n.bit_length())|m
    return code.to_bytes((n.bit_length()+width(n,m)+m+7)//8,'little')
def decode(packet,n):
    a=int.from_bytes(packet,'little')
    m=a&((1<<n.bit_length())-1)
    assert m<=n
    val=a>>n.bit_length()
    bits=val&((1<<m)-1);rank=val>>m
    assert rank<comb(n,m)
    out=[None]*n
    i=m
    for j in range(n-1,-1,-1):
        if not i:break
        c=comb(j,i)
        if c<=rank:
            rank-=c;i-=1;out[j]=(bits>>i)&1
    assert not i and rank==0
    return out
def entropy(p):
    return 0 if p in (0,1) else -p*log2(p)-(1-p)*log2(1-p)
def size(v):
    t=now();b=encode(v);c=now()
    assert decode(b,len(v))==v
    d=now();m=sum(z!=None for z in v);n=len(v)
    return dict(n=n,m=m,rate=m/n,select_bytes=len(b),all_bytes=ceil(n/8),free_mask_bytes=ceil(m/8),bits_per_row=8*len(b)/n,limit=entropy(m/n)+m/n,enc_us=(c-t)*1e6,dec_us=(d-c)*1e6)
def main():
    from itertools import product
    for n in range(1,9):
        for v in product((None,0,1),repeat=n):assert decode(encode(v),n)==list(v)
    lo=0;hi=.5
    for _ in range(65):
        p=(lo+hi)/2
        if entropy(p)+p>1:hi=p
        else:lo=p
    print('crossing',lo,'exhaustive words',sum(3**n for n in range(1,9)))
    rng=np.random.default_rng(8280)
    tests=[]
    for n in (24,72,256,2048):
        for p in (.0,.05,.1,.15,.20,.225,.25,1/3,.5,.75,.95,1.):
            v=[int(x) for x in rng.integers(2,size=round(n*p))]+[None]*(n-round(n*p));rng.shuffle(v)
            tests.append(size(v))
    table('results/codec.csv',tests)
    L=read('results/policy.json');cases=[('chains',synthetic(i).initial) for i in range(9000,9064)]
    cases.extend((vis,items) for method,vis,rep,items,packs in make_messages() if method=='slots')
    cases.append(('batch1536',[o for view,x in cases if view=='chains' for o in x]))
    panel=[]
    for view,items in cases:
        for pol in ['confidence','conflict','channel','simple','error','learn3','learn9','learn18','gap']:
            v=[o.key if action(pol,o,L)=='map' else None for o in items]
            panel.append(dict(panel=view,policy=pol,**size(v)))
    table('results/observed_codec.csv',[dict(panel=v,policy=k,**means(d,'n m rate select_bytes all_bytes free_mask_bytes bits_per_row enc_us dec_us')) for (v,k),d in group(panel,'panel policy').items()])
    # Actual calibration of predicted net gain, allowing negative outcomes
    collection=[]
    for view in 'base bad named certain flip silent clean'.split():collection.append((view,read('results/sim_'+view+'.json.gz')['diag']))
    for method in ['slots','direct','kin_nli']:
        collection.append((method,[r for r in rows('results/external_signals.csv') if r['method']==method]))
    ds=[]
    for v,z in collection:
        h=group(z,'pred_gain')
        ds.append(dict(dataset=v,n=len(z),prediction=avg(r['pred_gain'] for r in z),observed=avg(r['gain'] for r in z),mae_bins=sum(abs(sum(float(r['gain'])-float(r['pred_gain']) for r in a)) for a in h.values())/len(z),
                 mse=avg((float(r['gain'])-float(r['pred_gain']))**2 for r in z)))
    table('results/gain_cal.csv',ds)
if __name__=='__main__':main()
