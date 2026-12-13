"""Record-local ranker. Only original query and record text affect the score."""
from rank import features
from stream import verify,SOURCE,SOURCE_SHA,schedule,spans,read,dump,serial
from pathlib import Path
import hashlib,numpy as np
def pointwise(size,tf):
    # Saturated term frequency, reference length 100 and uniform term weights.
    d=1.5*(.25+.75*size/100)
    values=(tf*2.5/(tf+d[:,None])).sum(axis=1)
    return np.argsort(-values,kind='stable')
def fixed_norm(texts,q):
    from rank import terms
    from collections import Counter
    query=sorted(set(terms(q)))
    vals=[]
    for t in texts:
        counts=Counter(terms(t))
        vals.append(sum(2.5*counts[k]/(1.5+counts[k]) for k in query if counts[k]))
    return np.argsort(-np.asarray(vals),kind='stable')
def run(second=False):
    import json
    verify(SOURCE,SOURCE_SHA)
    with SOURCE.open('rb') as src:
        for span in spans('test'):
            j=span['case'];fn='fixed' if second else 'pointwise';out=Path(f'runs/{fn}/{j}.json')
            if out.exists():continue
            row=read(src,span);blocks,_=schedule(row)
            messages=[record for block in blocks for record in block]
            shape=json.loads(Path(f'runs/shape/{j}.json').read_text())
            assert hashlib.sha256(b''.join(map(serial,messages))).hexdigest()==shape['hash']
            if second:
                dump(out,fixed_norm(messages,row['question']).tolist())
                continue
            size,tf=features(messages,row['question'])
            order=pointwise(size,tf)
            # Verify that a thinned ranking is precisely the restricted full order.
            sample=np.arange(len(size))[::3]
            assert np.array_equal(order[order%3==0],sample[pointwise(size[sample],tf[sample])])
            dump(out,order.tolist())
if __name__=='__main__':run();run(True)
