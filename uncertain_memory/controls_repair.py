"""Validate the corrected endpoint adapter and restore unchanged NLI/cue predictions."""
from controls import ROOT,sha,controls,ROLES,names
import json
old=ROOT/'retired/controls/results/controls.json'
new=ROOT/'results/controls.json'
assert __debug__ and sha(old)=='c7829a05ef013d39fbab7c459d174a2a61ef53367d6eb02dc26d05664c46b257'
assert sha(ROOT/'stimuli.json')=='d99017030dda27de1cb5e88e757703146bfbda5b6dc2b9f5b5441c646b2cb81a'
samples=json.loads((ROOT/'stimuli.json').read_bytes())
ids=[s['id'] for s in samples]
data=json.loads(old.read_bytes())
fresh=controls([s['text'] for s in samples])
assert fresh['cue']==[data['cue'][k] for k in ids]
for name in ('hand','tiny'):
    for sample,out in zip(samples,fresh[name],strict=True):
        k=sample['id']
        prev=data[name][k]
        r=prev['dst']
        converted=dict(prev,dst=prev['role'],role=ROLES[r] if isinstance(r,int) else r)
        assert out==converted,(name,k)
        participants=(*names(sample['text']),'?')
        assert out['src'] in participants and out['dst'] in participants
        data[name][k]=out
    print(name,len(fresh[name]),'verified against original positions')
assert all(list(v)==ids for v in data.values())
b=(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False)+'\n').encode()
assert not new.exists() or sha(new)==sha(old) or new.read_bytes()==b
tmp=new.with_suffix('.tmp')
tmp.write_bytes(b)
tmp.replace(new)
print('NLI and cue identical. controls_sha',sha(ROOT/'controls.py'),'output_sha',sha(new))
