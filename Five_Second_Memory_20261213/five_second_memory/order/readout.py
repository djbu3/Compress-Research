from bench import *
import csv
stage=sys.argv[1];n=3 if stage=='rep' else 1
runs=[gz(f'order/{stage}{i}.gz') for i in range(n)];rows=sum([r['rows'] for r in runs],[])
keys={(r['seed'],r['subject'],r['i']) for r in rows if r['mut']} & {(r['seed'],r['subject'],r['i']) for r in rows if not r['mut']}
a=[u for u in rows if (u['seed'],u['subject'],u['i']) in keys]
a.sort(key=lambda u:(u['mut'],u['seed'],u['subject'],u['i']))
d0,d1=a[:len(keys)],a[len(keys):];assert len(d0)==len(d1)
def v(k,mut=False):
    return np.array([u[k] for u in (d1 if mut else d0)],float)
def fill(c):return np.full(len(keys),c,dtype=float)
d={'O01':(v('same'),fill(1)),'O02':(v('wrong'),v('correct')),'O03':(v('same',1),v('same')),
   'O04':(v('sameval',1),v('same',1)),'O05':(v('upper80'),v('separate80')),'O06':(v('upper128'),v('upper80')),
   'O07':(v('upperpre'),v('upperat')),'O08':(v('k',1),v('k')),'O09':(v('deep'),v('hidden')),
   'O10':(v('phrase'),v('linear')),'O11':(v('deep',1),v('deep')),'O12':(v('adverse'),v('deep')),
   'O13':(v('deepbit'),v('hidden')),'O14':(v('abstain128'),v('hidden128'))}
assert np.all(v('same')==1)
out=[]
for pred in csv.DictReader(open('order/predictions.tsv'),delimiter='\t'):
    i=pred['id'];y,x=d[i];m=1 if i=='O08' else 100
    g={s:[j for j,r in enumerate(d0) if r['seed']==s] for s in sorted({u['seed'] for u in d0})}
    dlt=np.array([(y[z]-x[z]).mean()*m for z in g.values()])
    score=np.mean([y[z].mean()*m for z in g.values()]);base=score-dlt.mean()
    delta=dlt.mean();threshold=float(pred['target'])
    good=abs(delta)<1e-10 if i=='O01' else delta>=threshold-1e-9 if i=='O11' or threshold>=0 else delta<=threshold+1e-9
    out.append(dict(**pred,stage=stage,seed=list(g),nitems=len(keys),score=score,base=base,delta=delta,se=float(dlt.std(ddof=1)/len(g)**.5) if len(g)>1 else None,passes=bool(good),shared_s=sum(r['t'] for r in runs),peak=max(r['peak'] for r in runs)))
    print(i,round(score,3),round(base,3),round(delta,3),good)
dump(f'order/{stage}.json',out)
for b in (False,True):
    print(len(keys)//2,'pairs',b,'c',np.percentile(v('c',b),[0,50,100]),'U',np.percentile(v('u',b),[0,50,100]))

print("n-gram collision rates",v("grams").mean(0))
