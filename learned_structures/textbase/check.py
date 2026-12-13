"""Invented observations only. Test ranking, charging and label-free determinism."""
import json
import resource
from time import perf_counter
import numpy as np
from textbase.api import load, _BM25, _rrf

def main():
    idx = _BM25(['black cat','white cat','cat'])
    assert idx.score(['black'])[0,0] > 0 and not idx.score(['black'])[0,1:].any()
    assert np.allclose(idx.score(['cat cat']),2*idx.score(['cat']))
    assert np.array_equal(_rrf(np.array([[0,1,2]]),np.array([[1,0,2]])),[[0,1,2]])
    docs = [
        'Betsy collected a ripe pear from the fruit tree.',
        'The capital of France is Paris.',
        'The tallest peak in the world is Mount Everest.',
        'Add flour to the mixing bowl.',
        'Copper conducts electricity.',
        'Owls can rotate their necks.',
        'Sailors spend many nights at sea.',
        'The duck was swimming in a lake.',
        'Maira coached Eduardo at the pool.',
        'Eduardo coached Maira on Saturday.',
        'Boil water to make tea.',
        'The price of rice has changed.',
    ]
    qs = ['What is the capital of France?', 'What is the tallest mountain in the world?', 'Who coached Maira?', 'Who coached Eduardo?']
    model = load()
    print(json.dumps(dict(load_ms=model.load_ms,nparams=model.nparams)),flush=True)
    for repeat in range(2):
        t = perf_counter()
        r = model.run(docs,qs)
        print(json.dumps(dict(nq=len(qs),nd=len(docs),elapsed_ms=(perf_counter()-t)*1000,
                     cost=model.cost,peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                     first={k:v[:,0].tolist() for k,v in r.items()})),flush=True)
        for key,arr in r.items():
            assert np.array_equal(arr[:2,0],[1,2]),key
            assert np.all(np.sort(arr,1)==np.arange(len(docs))[None,:])
            if repeat:assert np.array_equal(arr,previous[key])
        assert np.array_equal(r['ce'][:,10:],r['hybrid'][:,10:])
        assert np.array_equal(np.sort(r['ce'][:,:10],1),np.sort(r['hybrid'][:,:10],1))
        previous=r
    assert all(v[0,0]==0 for v in model.run(['Only record.'],['New question?']).values())
    print('PASS')

if __name__=='__main__':main()
