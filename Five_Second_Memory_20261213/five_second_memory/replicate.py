from search import *
methods='random lookup bm25 content stem bigram mmr_0.5 ppr neighbor_2 prf_5_0.2 knap cover tfidf pair schema grammar bridge:capital bridge:gated route:morph route:source route:hops route:clock route:defer route:reuse route:onehop route:swap'.split()
pairs=[('route:defer',k) for k in ['route:clock','route:hops','stem','content','mmr_0.5','bm25','route:reuse','route:source']]+[('route:hops',k) for k in ['route:source','route:swap','route:onehop']]+[('stem','content'),('bigram','content'),('bridge:capital','bridge:outside')]
def go(stage):
    n=3 if stage=='rep' else 1;rows={}
    for k in methods+['bridge:outside']:
        results=[job(k,stage,p) for p in range(n)]
        rows[k]={v:np.array([[r[v] for data in results for r in data['views'][var]['rows']] for var in ('plain','paraphrase')]) for v in ['b80','b128','time','one','multi','open','search']}
        print(k,round(rows[k]['b80'].mean(),4),round(rows[k]['time'].mean(),3))
    data={}
    for a,b in pairs:
        z=rows[a]['b80']-rows[b]['b80'];d=z.mean(0);c=z.mean(1).tolist()
        data[a+' / '+b]=dict(**beat.effect(d),cond=c,passed=beat.gate(d,c,stage))
    dump(f'scores/{stage}/paired.json',data)
if __name__=='__main__':go(sys.argv[1])
