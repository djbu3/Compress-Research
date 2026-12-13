"""Mechanistic probe with artificial token contexts only. No dataset loader or scoring."""
import torch, time, csv, itertools
from nets import encode
from pointer import TagNet
from pathlib import Path
def probe():
    rows=[]
    for seed,lr in itertools.product((17,53),(.012,.006)):
        c=torch.load(f'models/rep_ptrMask_{seed}_{lr}.pt',map_location='cpu',weights_only=True)
        v=c['voc']; model=TagNet(len(v)+2,'cnn','ask',True)
        model.load_state_dict(c['models']['ask']);model.eval()
        assert 'xyz' not in v and all(x in v for x in ('january','april','in','who','?','.'))
        suffix=[' '.join(w) for w in itertools.product(('a','the'),('who','as'),('was','in'),('partner','of'),('mentor','?'))]
        for prefix in ('Xyz. In','Xyz. In the','Xyz? In','Who. In'):
            margins=[]; chosen=[]
            for month in ('January','April'):
                lines=[f'{prefix} {month} {tail}' for tail in suffix]
                x,seq=encode(lines,v)
                with torch.no_grad(): raw=model(x)[1][:,1]
                assert all(t[1] in ['.','?'] for t in seq)
                g=(raw[:,1:].amax(1)-raw[:,0]).tolist()
                assert max(g)-min(g)<1e-5
                margins.append(g[0]); chosen.append(int(raw[0].argmax()))
            if prefix.endswith('the'):assert abs(margins[0]-margins[1])<1e-5
            rows.append(dict(seed=seed,lr=lr,prefix=prefix,suffixes=len(suffix),jan=margins[0],apr=margins[1],jan_tag=chosen[0],apr_tag=chosen[1]))
    return rows
if __name__=='__main__':
    t=time.perf_counter()
    rows=probe()
    with open('tables/local.csv','w') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    print('cells',len(rows)*2,'artificial strings',sum(d['suffixes']*2 for d in rows),'warm seconds',time.perf_counter()-t)
