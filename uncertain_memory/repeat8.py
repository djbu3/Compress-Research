from utils8 import *
import math
def infer():
    import torch
    from transformers import AutoModelForSequenceClassification,AutoTokenizer
    z=read('natural/repeat_blind.json');p=Path.home()/'.cache/uncertain8/nli'
    tok=AutoTokenizer.from_pretrained(p,local_files_only=True);m=AutoModelForSequenceClassification.from_pretrained(p,local_files_only=True).eval()
    start=now();scores={}
    for j in range(0,len(z),12):
        batch=z[j:j+12]
        text=[(r['text'].replace('@',''),f'{a} is a child of {b}.') for r in batch for a,b in [('Nora','Owen'),('Owen','Nora')]]
        with torch.inference_mode():s=m(**tok(*zip(*text),return_tensors='pt',padding=True)).logits.softmax(-1)[:,1].reshape(-1,2).tolist()
        for r,(a,b) in zip(batch,s):scores[r['id']]=a/(a+b)
    print('warm',now()-start)
    dump('results/repeat_prob.json',scores)
def summarize():
    p=read('results/repeat_prob.json')
    g=read('natural/repeat_key.json')
    raw={r['id']:r['text'] for r in read('natural/repeat_blind.json')}
    rv={r['id']:r for r in rows('natural/repeat_review.csv')}
    runs=[]
    for j in range(0,len(g),2):
        a,b=g[j:j+2];assert a['child']==b['child']
        for first,last in ((a,b),(b,a)):
            x,y=first['id'],last['id'];u,v=p[x],p[y]
            conf=lambda a:max(a,1-a)
            sel=u if conf(u)>=conf(v) else v
            z=u*v/(u*v+(1-u)*(1-v))
            assert (sel>=.5)==(z>=.5) or abs(u+v-1)<1e-8
            direct=[rv[k]['child'] for k in [x,y] if rv[k]['support']=='direct']
            label=direct[0] if len(set(direct))==1 else None
            for key,s in [('first',u),('last',v),('max',sel),('pool',z),('threshold',u if conf(u)>=.8 else v)]:
                pred='Nora' if s>=.5 else 'Owen'
                step1=enc([raw[x]]) if key=='pool' else enc(['Nora','Owen','parent',int(u>=.5),u if key=='max' else None if key!='threshold' else int(conf(u)>=.8)])
                step2=enc([raw[x],raw[y]]) if key=='pool' else enc(['Nora','Owen','parent',int(s>=.5)])
                runs.append(dict(pair=j//2,first=x,second=y,policy=key,truth=first['child'],direct=label,prediction=pred,initial=int((u>=.5)==(first['child']=='Nora')),correct=int(pred==first['child']),reviewed=int(pred==label) if label else None,b0=len(step1),b1=len(step2),tokens=cost(step2)))
    table('results/repeated_rows.csv',runs)
    agg=[]
    for (k,),a in group(runs,'policy').items():
        differences=[avg(r['correct']-r['initial'] for r in b) for b in group(a,'pair').values()]
        agg.append(dict(policy=k,pairs=len(differences),**means(a,'correct reviewed b0 b1 tokens'),**interval(differences)))
    table('results/repeated.csv',agg)
if __name__=='__main__':
    if not Path('results/repeat_prob.json').exists():infer()
    if Path('natural/repeat_review.csv').exists():summarize()
