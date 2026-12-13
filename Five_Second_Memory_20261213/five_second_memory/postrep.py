from search import *
def go(s):
    n=3 if s=='rep' else 1
    keys=sorted({k for a in plan('posterior') for k in a[:2]});data={}
    for k in keys:
        rows=[job(k,s,i) for i in range(n)]
        data[k]={m:np.array([[r[m] for p in rows for r in p['views'][variant]['rows']] for variant in ('plain','paraphrase')]) for m in ('b80','b128','b256','b48','multi','time','open','search')}
        print(k,*[round(data[k][m].mean(),4) for m in data[k]])
    for key,other in [('linear-top','linear'),('hidden-top','hidden')]:
        old=gz('neural/rep/'+other+'.gz') if s=='rep' else None
        if old:
            for k in ['b48','b80','b128','multi']:assert np.allclose(data['posterior:'+key][k],np.array([[r[k] for r in old[v]['rows']] for v in ('plain','paraphrase')]))
    out=[]
    for a,b,d,h,f in plan('posterior'):
        for k in ('b80','b128','b256','multi'):
            Z=data[a][k]-data[b][k];delta=Z.mean(0);c=Z.mean(1).tolist()
            out.append(dict(a=a,b=b,metric=k,conditions=c,**beat.effect(delta),pass80=(k=='b80' and beat.gate(delta,c,s))))
    dump(f'scores/{s}/postpaired.json',out)
if __name__=='__main__':go(sys.argv[1])
