"""Lossless normalized chat archive. ./run src/serve.py query deployment/42/switch.z '...' [--ce ce]"""
import os,sys
from pathlib import Path
if Path('assets/tokenizer.json').exists():os.environ['BASE']='.'
from codec import *
from spans import *
from policies import flatten
import argparse

class Archive:
    def __init__(self,blob):
        stream,keys=restore(blob);assert not keys
        self.rows=decode(stream)
        self.text=passages(self.rows);self.groups=groups(self.text,'pair')
        self.docs=[visible(self.text,g,'pair') for g in self.groups]
        self.bm=invindex(self.docs)
        self.cost=np.array([tokens(t+'\n') for t in self.text])
    def rank(self,q,model=None):
        score=lexical(self.bm,[q]);indices=order(score)[0]
        charge={}
        if model is not None:
            from neural import forward
            idx=indices[:32]
            vals,charge=forward(model,[(q,self.docs[i]) for i in idx],True)
            # Stable ties on original position. Preserve the remaining lexical order exactly.
            scores=np.full(len(score[0]),-np.inf);scores[idx]=vals[:,0]
            indices=np.r_[order(scores)[:len(idx)],indices[len(idx):]]
        return list(dict.fromkeys(i for k in indices for i in self.groups[k])),charge
    def retrieve(self,q,model=None,budget=256):
        ranking,charge=self.rank(q,model)
        k=int(self.cost[ranking].cumsum().searchsorted(budget,side='right'))
        return ''.join(self.text[i]+'\n' for i in ranking[:k]),charge

def update(path,sess):
    dst=Path(path);prior=decode(restore(dst.read_bytes())[0]) if dst.exists() else []
    assert set(sess)=={'date','session','turns'}
    rows=prior+raw_session(sess);data=snapshot_bytes(dialogue(rows))
    assert decode(restore(data)[0])==rows
    tmp=dst.with_suffix('.tmp');tmp.write_bytes(data);tmp.replace(dst)
def test_live():
    from neural import load,forward
    model=load('ce');t0=now();forward(model,[('warm','up')],True)
    out=[]
    for h in TEST:
        d=read('jobs/test/'+h+'.json');f=Path('deployment',h,'switch.z')
        b=now();a=Archive(f.read_bytes());init=now()-b
        assert a.text==d['arms']['raw']['records']
        for i,q in enumerate(d['qs']):
            for mode in ['bm_pair','lexpair32']:
                t1=now();ret,c=a.retrieve(q,model if mode=='lexpair32' else None);ms=(now()-t1)*1000
                assert tokens(ret)<=256
                out.append(dict(h=h,arm='raw',rule=mode,qid=i,ms=ms,query_tokens=0,ce_count=c.get('n',0),ce_tokens=c.get('tokens',0),payload=sha(ret),load_ms=1000*init))
        table('live_archive.csv',out);log(h,len(out),now()-t0)
    log('WALL',now()-t0)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['bench','append','query'])
    parser.add_argument('archive',nargs='?');parser.add_argument('input',nargs='?')
    parser.add_argument('--ce');parser.add_argument('--budget',type=int,default=256)
    args=parser.parse_args()
    if args.mode=='bench':test_live()
    elif args.mode=='append':update(args.archive,read(args.input))
    else:
        model=None
        if args.ce:
            from neural import load
            model=load(args.ce)
        print(Archive(Path(args.archive).read_bytes()).retrieve(args.input,model,args.budget)[0],end='')
