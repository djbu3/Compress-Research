"""Frozen text controls for Study 8. Only input texts enter inference."""
import os, sys, re, json, hashlib, time, resource
from pathlib import Path
from contextlib import chdir

ROOT = Path(__file__).resolve().parent
PRE = ROOT.parent / 'learned_structures'
NLI = Path(os.environ.get('NLI_CACHE',Path.home()/'.cache/uncertain8/nli'))
SIGN = ('yes','maybe','no')
ROLES = ('mentor','partner','parent')
MONTH = ('January','April')
BATCH = 24
clock = time.perf_counter
sha = lambda f:hashlib.sha256(f.read_bytes()).hexdigest()


def names(x):
    a,b = re.findall(r'@([A-Za-z]+)', x)
    return a,b


def month(x):
    hits = set(re.findall(r'\b(?:January|April)\b',x,re.I))
    return next(iter(hits)).title() if len(hits)==1 else 'unknown'


def record(x,a,b,r,s,conf=None,**extra):
    return dict(src=a,dst=b,role=ROLES[r] if isinstance(r,int) else r,
                month=month(x),status=SIGN[s],conf=conf,**extra)


def from_s7(x, row, conf=None):
    a,r,b,s=row
    assert a in (*names(x),'?') and b in (*names(x),'?')
    return record(x,a,b,r,s,conf=conf)


def controls(texts):
    start=clock()
    sys.path.insert(0,str(PRE))
    with chdir(PRE):
        import torch
        import harness
        import nets
        from transfer.cue import cue
        import freeze
        torch.manual_seed(17)
        p=PRE/'models/rep_ptrMask_17_0.012.pt'
        assert sha(p)==json.loads((PRE/'plans.lock').read_text())['hashes']['models/'+p.name]
        tiny=harness.loadnet('ptrMask',17,.012)
        rules=harness.loadnet('hand')
        assert not tiny.models['write'].training
    print('study7_load_s',clock()-start,'checkpoint_sha',sha(p),'torch',torch.__version__,flush=True)
    start=clock()
    hand=[from_s7(x,w) for x,w in zip(texts,rules.write(texts),strict=True)]
    print('hand_s',clock()-start,flush=True)
    start=clock()
    hints=[]
    for x in texts:
        a,b=names(x)
        hints.append(record(x,*((a,b) if cue(x) else (b,a)),2,0))
    print('cue_s',clock()-start,flush=True)
    start=clock()
    copied=[]
    # Obtain endpoint logits by a read-only hook, without changing the old decoder.
    probs=[]
    def collect(m,args,res):
        (i,j,*_),_=res
        probs.extend((i.softmax(1).amax(1)*j.softmax(1).amax(1)).tolist())
    hook=tiny.models['write'].register_forward_hook(collect)
    for k in range(0,len(texts),64):
        part=texts[k:k+64]
        probs.clear()
        batch=tiny.write(part)
        copied.extend(from_s7(x,w,conf=p) for x,w,p in zip(part,batch,probs,strict=True))
    hook.remove()
    print('tiny_s',clock()-start,flush=True)
    return dict(hand=hand,cue=hints,tiny=copied)


def nli_controls(texts):
    start=clock()
    import torch
    import transformers
    from transformers import AutoModelForSequenceClassification,AutoTokenizer
    kw=dict(local_files_only=True,trust_remote_code=False)
    tok=AutoTokenizer.from_pretrained(NLI,**kw)
    model=AutoModelForSequenceClassification.from_pretrained(NLI,**kw,use_safetensors=True).eval()
    assert model.config.id2label=={0:'contradiction',1:'entailment',2:'neutral'}
    print('transformers',transformers.__version__,'model_params',sum(p.numel() for p in model.parameters()),
          'nli_load_s',clock()-start,flush=True)
    start=clock()
    lengths=[]
    @torch.inference_mode()
    def score(prompts):
        count=len(prompts[0])
        pairs=[(x.replace('@',''),hyp) for x,hyps in zip(texts,prompts,strict=True) for hyp in hyps]
        ids=sorted(range(len(pairs)),key=lambda i:sum(len(v) for v in pairs[i]))
        slots=torch.zeros(len(ids),3)
        for j in range(0,len(ids),BATCH):
            ix=ids[j:j+BATCH]
            a,b=zip(*(pairs[i] for i in ix))
            batch=tok(list(a),list(b),padding=True,truncation=False,return_tensors='pt')
            assert batch.input_ids.size(1)<=model.config.max_position_embeddings
            lengths.extend(batch.attention_mask.sum(1).tolist())
            slots[ix]=model(**batch).logits.softmax(1)
        return slots.reshape(len(texts),count,3)

    prompts=['The claim is confirmed.','The claim is only a possibility.',
             'The claim is denied.','This concerns January.','This concerns April.']
    meta=score([prompts]*len(texts))
    print('nli_meta_s',clock()-start,flush=True)
    hypotheses=[]; status=[]; dates=[]
    for x,dist in zip(texts,meta):
        si=int(dist[:3,1].argmax())
        mi=int(dist[3:,1].argmax())
        dates.append(MONTH[mi] if int(dist[3+mi].argmax())==1 else 'unknown')
        status.append(SIGN[si])
        a,b=names(x)
        candidates=[]
        for u,v in ((a,b),(b,a)):
            for claim in (f'{v} is the mentor of {u}', f'{u} chose {v} as a partner', f'{u} is a child of {v}'):
                candidates.append((claim,'It is possible that '+claim,'It is not true that '+claim)[si]+'.')
        hypotheses.append(candidates)
    scores=score(hypotheses)
    out=[]
    for x,p,m,s,t in zip(texts,scores,meta,status,dates,strict=True):
        win=int(p[:,1].argmax())
        typ=ROLES[win%3]
        a,b=names(x)
        if win>=3:a,b=b,a
        other=(win+3)%6
        conf=float(p[win,1]/(p[win,1]+p[other,1]))
        out.append(dict(src=a,dst=b,role=typ if int(p[win].argmax())==1 else 'unknown',
                        month=t,status=s,conf=conf,top_type=typ,entail=float(p[win,1]),
                        nli_scores=torch.cat((m,p)).tolist()))
    print('nli_total_s',clock()-start,'pairs',len(lengths),'tokens',sum(lengths),
          'max_tokens',max(lengths),'batch',BATCH,flush=True)
    return out


def main():
    assert __debug__
    start=clock()
    samples=json.loads((ROOT/'stimuli.json').read_bytes())
    ids=[d['id'] for d in samples]
    assert len(set(ids))==len(samples)==264
    texts=[d['text'] for d in samples]
    print('n_examples',len(texts),'controls_sha',sha(ROOT/'controls.py'),
          'stimuli_sha',sha(ROOT/'stimuli.json'),flush=True)
    data=controls(texts)
    data['nli']=nli_controls(texts)
    results={method:dict(zip(ids,rows,strict=True)) for method,rows in data.items()}
    for rows in results.values():
        for r in rows.values():
            assert r['month'] in (*MONTH,'unknown') and r['status'] in SIGN
            assert r['conf'] is None or 0<=r['conf']<=1
    output=ROOT/'results/controls.json'
    data=(json.dumps(results,indent=1,ensure_ascii=False,allow_nan=False)+'\n').encode()
    if output.exists():
        assert output.read_bytes()==data, 'predictions already exist and differ'
    else:
        with output.open('xb') as f:f.write(data)
    print('total_s',clock()-start,'rss_KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
          'output_sha',sha(output),flush=True)


if __name__=='__main__':
    main()
