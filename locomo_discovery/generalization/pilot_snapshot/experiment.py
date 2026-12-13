"""Build traces. Source labels remain in the scorer process."""
import argparse, hashlib, json, resource, time
from pathlib import Path
from tokenizers import Tokenizer
from projection import SOURCE,SOURCE_SHA,TOKENIZER,TOKENIZER_SHA,ROOT,verify,spans,read_case,put,writejson
from retriever import records,Corpus,prefix_trace,CONTROLS,POLICIES
clock=time.perf_counter


def run(split, policies=POLICIES, methods=CONTROLS, suffix=''):
    base=ROOT/'runs'/f'{split}{suffix}'
    base.mkdir(parents=True,exist_ok=True)
    out=base/'traces.jsonl'
    done=set()
    if out.exists():
        with out.open() as f:
            for line in f:
                r=json.loads(line)
                done.add((r['case'],r['policy']))
    t0=clock()
    verify(SOURCE,SOURCE_SHA)
    verify(TOKENIZER,TOKENIZER_SHA)
    tok=Tokenizer.from_file(str(TOKENIZER))
    init=clock()-t0
    print('Initialized',round(init,3),'seconds',flush=True)
    total=0
    with SOURCE.open('rb') as stream,out.open('a') as f:
        for span in spans(split):
            case=span['case']
            if all((case,p) in done for p in policies):continue
            a=clock()
            h,q=read_case(stream,span)
            load=clock()-a
            for pol in policies:
                if (case,pol) in done:continue
                a=clock()
                rows=list(records(h,pol,tok))
                make=clock()-a
                total_bytes=sum(len(r.text.encode()) for r in rows)
                db=Corpus(rows)
                methods_out={}
                for method in methods:
                    a=clock()
                    order,idx=db.rank(method,q)
                    rank=clock()-a
                    a=clock()
                    result=prefix_trace(rows,order,tok)
                    result.update(index_s=idx,rank_s=rank,serialize_s=clock()-a)
                    methods_out[method]=result
                put(f,dict(case=case,policy=pol,load_s=load,make_s=make,records=len(rows),
                           bytes=total_bytes,methods=methods_out))
                f.flush()
                total+=1
            if (case+1)%20==0:
                print(case+1,'done',round(clock()-t0,1),'s',flush=True)
    stats=dict(processed=total,init_s=init,wall_s=clock()-t0,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(stats,flush=True)
    with (base/'timings.jsonl').open('a') as f:put(f,stats)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('split',choices=['dev','test'])
    p.add_argument('--suffix',default='')
    a=p.parse_args()
    run(a.split,suffix=a.suffix)
