from neural import *
from policies import shortlist,flatten
from tokenizers import Tokenizer
def main():
    assert sha(Path('ce/model.safetensors').read_bytes())=='821d1aa69520101d6e0737f78a042ae25b19e5cb9160701909d10434f4aeb0ae'
    t0=now();obj=load('ce');enc=obj[0];tok=Tokenizer.from_file('/model/tokenizer.json')
    print(torch.__version__,transformers.__version__,torch.cuda.get_device_name(0))
    forward(obj,[('warm up','example')],True)
    for p in sorted((Path('ce_jobs')/sys.argv[1]).glob('*.gz')):
        out=Path('score')/sys.argv[1]/p.stem;out.parent.mkdir(parents=True,exist_ok=True);name=str(out)+'.json.gz';dest=str(out)+'.npz'
        sig=sha(p.read_bytes())
        if Path(name).exists() and Path(dest).exists() and str(np.load(dest)['sha'])==sig:continue
        with gzip.open(p,'rt') as f:d=json.load(f)
        q=d['q'];stats=dict(sha=sig,live={},count={})
        if not Path(dest).exists() or str(np.load(dest)['sha'])!=sig:
            y,info=forward(obj,[(q[j],x) for j,x in d['missing']],True)
            npfile(dest,y=y[:,0],sha=sig,info=json.dumps(info))
        stats['info']=json.loads(str(np.load(dest)['info']))
        log('scored',p.stem,stats['info'],now()-t0)
        lengths=lambda x:np.array(list(map(len,enc(x,add_special_tokens=False)['input_ids'])))
        qlen=lengths(q)
        for key,x in d['arms'].items():
            for kind in ['pair']:
                t=now();label=key+'_'+kind;stats['live'][label]=[]
                g=[(j,) for j in range(len(x))] if kind=='one' else groups(x,'pair')
                texts=['\n'.join(x[i] for i in b) for b in g]
                ix=invindex(texts)
                prices=np.array([len(tok.encode(a+'\n',add_special_tokens=False)) for a in x])
                build=(now()-t)*1000
                ct=lengths(texts)
                charged=(ct[order(lexical(ix,q))[:,:32]]+qlen[:,None]+3).sum(1)
                stats['count'][label]=float(charged.mean())
                for j in sorted(range(len(q)),key=lambda j:sha('live2/'+str(j)))[:8]:
                    t=now();a=lexical(ix,[q[j]]);top=order(a)[:,:32]
                    val,cost=forward(obj,[(q[j],texts[i]) for i in top[0]],True)
                    logits=np.full_like(a,-1e4);logits[0,top[0]]=val[:,0]
                    rr=flatten(order(shortlist(logits,top,a)),g,len(x))[0]
                    k=int(np.searchsorted(prices[rr].cumsum(),256,side='right'))
                    body=''.join(x[i]+'\n' for i in rr[:k])
                    elapsed=(now()-t)*1000
                    assert cost['tokens']==charged[j] and len(tok.encode(body,add_special_tokens=False))<=256
                    stats['live'][label].append(dict(ms=elapsed,load_ms=build,q=j,first=rr[:k].tolist(),charge=cost['tokens'],pairs=len(top[0]),peak=cost['peak'],hash=sha(body)))
        with gzip.open(name+'.tmp','wt') as f:json.dump(stats,f)
        Path(name+'.tmp').replace(name)
        log('finished',p.stem,now()-t0)
    log('wall',now()-t0)
if __name__=='__main__':main()
