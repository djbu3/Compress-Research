from utils8 import *
import runpy,sys,resource
def main():
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    cue=runpy.run_path('../learned_structures/transfer/cue.py')['cue']
    data=[z for z in read('stimuli.json') if z['id'][0] in 'nh']+read('natural/confirm.json')
    root=Path.home()/'.cache/uncertain8/nli'
    tok=AutoTokenizer.from_pretrained(root,local_files_only=True)
    model=AutoModelForSequenceClassification.from_pretrained(root,local_files_only=True).eval()
    t=now();pred={}
    with torch.no_grad():
        for j in range(0,len(data),12):
            sample=data[j:j+12]
            a=[(z['text'].replace('@',''),f'{x} is a child of {y}.') for z in sample for x,y in (('Nora','Owen'),('Owen','Nora'))]
            batch=tok(*zip(*a),return_tensors='pt',padding=True)
            val=model(**batch).logits.softmax(-1)[:,1].reshape(-1,2).tolist()
            for row,(p,q) in zip(sample,val):
                pred[row['id']]=dict(prob_nora=p/(p+q),cue=cue(row['text']),score=[p,q])
    print(len(pred),now()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    dump('results/kin.json',pred)
if __name__=='__main__':main()
