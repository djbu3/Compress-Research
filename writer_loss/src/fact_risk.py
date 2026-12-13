"""Synthetic truth accessible to this diagnostic only. Never called by policies."""
from metrics import *
def rows(name,kinds):
    lab=labels(name,'fact');out=[]
    for s in syn(name):
        feats=features(s);draft=[tok(untimed(v)) for v in s['event']]
        allv=set().union(*draft)
        for i,v in enumerate(s['facts']):
            t=v['turn'];g=feats[t];a=tok(v['text']);n=max(1,len(a));b=[len(a&c)/n for c in draft]
            extra=[len(a),len(a-allv)/n,max(b,default=0),float(a<=allv),sum(j>0 for j in b)]
            out.append(dict(id=s['id'],i=i,kind=v['kind'],y=int(lab[s['id'],i]['y']=='M'),source=g,
                pre=g['pre']+[int(v['kind']==k) for k in kinds],post=g['post']+extra))
    return out
def main():
    kinds=sorted({r['kind'] for s in syn('seed') for r in s['facts']})
    a=rows('seed',kinds);t=rows('transfer',kinds)
    labels2={}
    for pos,q in enumerate([(s['id'],i) for s in read('audit/graph.json') for i in range(len(s['claims']))]):
        v,w=readlab('graph_a')[pos],readlab('graph_b')[pos]
        if (v=='E')==(w=='E'):labels2[q]=int(v!='E')
    scores=[];cases=[]
    for key in ['seed','control','adaptive']:
        if key=='adaptive' and not Path('gpu/labels/adaptive_fact.jsonl').exists():continue
        g=a+([] if key=='seed' else rows(key,kinds))
        prev=np.mean([r['y'] for r in g]);rates={k:(1+sum(u['y'] for u in v))/(len(v)+2) for (k,),v in group(g,'kind').items()}
        no_extra=lambda v:[dict(u,post=u['source']['post']) for u in v]
        dp=train_rows('seed')+([] if key=='seed' else train_rows(key))
        for name,p in [('constant',[prev]*len(t)),('kind',[rates[r['kind']] for r in t]),('turn',predict([r['source'] for r in t],fit(dp))),('pre',predict(t,fit(g,pre=True))),('post',predict(no_extra(t),fit(no_extra(g)))),('fact',predict(t,fit(g)))]:
            z=[dict(pool=key,model=name,id=r['id'],i=r['i'],kind=r['kind'],p=v,y=r['y'],blind=labels2.get((r['id'],r['i']),-1)) for r,v in zip(t,p)]
            cases.extend(z)
            for ref,w in [('checker',z),('blind',[dict(r,y=r['blind']) for r in z if r['blind']>=0])]:
                scores.append(dict(pool=key,model=name,ref=ref,**quality(w)))
    table('tables/fact_risk.csv',scores);table('tables/fact_transfer.csv',cases)
if __name__=='__main__':main()
