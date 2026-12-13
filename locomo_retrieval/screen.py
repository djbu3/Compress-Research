"""Independent all-pairs NLI, no prompting, no benchmark QA and no visibility of rankings."""
from pathlib import Path
from support import *
import torch,transformers,numpy as np,sys,os
from transformers import AutoTokenizer,AutoModelForSequenceClassification
start=time.monotonic()
torch.manual_seed(17);torch.set_num_threads(2)
folder=os.environ.get("NLI","nli")
tokenizer=AutoTokenizer.from_pretrained(folder,local_files_only=True)
model=AutoModelForSequenceClassification.from_pretrained(folder,local_files_only=True,dtype=torch.float16,attn_implementation="sdpa").eval().cuda()
assert [model.config.id2label[i].lower() for i in range(3)]==['contradiction','entailment','neutral']
print(torch.__version__,transformers.__version__,tokenizer.__class__,torch.cuda.get_device_name(),time.monotonic()-start,flush=True)
@torch.inference_mode()
def grid(c):
    path=Path('tasks',c+'.json');h=sha(path.read_bytes())
    dest=Path('screen',c+'.npz');dest.parent.mkdir(exist_ok=True)
    manifest=dest.with_suffix('.json')
    if dest.exists() and manifest.exists() and read(manifest)['digest']==h:
        print('reused',c);return
    t=time.monotonic()
    data=read(path)
    raw,claims=data['records'],data['atoms']
    def pieces(texts):
        return tokenizer(texts,add_special_tokens=False,padding=False,truncation=False)['input_ids']
    a,b=pieces(raw),pieces(claims)
    def pair(i,j):return [0]+a[i]+[2,2]+b[j]+[2]
    assert pair(0,0)==tokenizer(raw[0],claims[0])['input_ids']
    lens=np.add.outer([len(x) for x in b],[len(x)+4 for x in a])
    assert lens.max()<=512
    order=lens.ravel().argsort(kind='stable')
    out=np.zeros((len(b),len(a),3),np.float32);cnt=0;pad=0;batch=0
    while cnt<len(order):
        ix=order[cnt:cnt+max(16,24576//int(lens.flat[order[cnt]]))]
        m=int(lens.flat[ix[-1]])
        vec=np.ones((len(ix),m),dtype=np.int32)
        ys,xs=np.divmod(ix,len(a))
        for k,(x,y) in enumerate(zip(xs,ys)):
            ids=pair(x,y)
            vec[k,:len(ids)]=ids
        inp=torch.as_tensor(vec,device='cuda',dtype=torch.long)
        logits=model(input_ids=inp,attention_mask=(inp!=1).long()).logits
        probs=logits.float().softmax(1).cpu().numpy()
        assert np.isfinite(probs).all()
        out[ys,xs,:]=probs
        pad+=len(ix)*m;cnt+=len(ix);batch+=1
        if batch==5 or batch%200==0:print(c,cnt,len(order),batch,round(time.monotonic()-t,1),flush=True)
    with dest.with_suffix('.tmp').open('wb') as f:np.savez_compressed(f,p=out)
    dest.with_suffix('.tmp').replace(dest)
    entry=dict(conv=c,digest=h,model='cross-encoder/nli-distilroberta-base',batches=batch,pairs=cnt,elapsed=time.monotonic()-t,
               tokens=int(lens.sum()),padded=pad,bytes=dest.stat().st_size,maximum=int(lens.max()),scores_sha256=sha(dest.read_bytes()))
    emit(manifest,entry);print(entry,flush=True)
for c in sys.argv[1:]:grid(c)
