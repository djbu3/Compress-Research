"""Check which controls share data, weights and orientation labels. Training data only."""
import torch as t
from pathlib import Path
import learn,train,pointer,freeze
freeze.verify()
def same(a,b):
    def read(f):return t.load(Path('models')/(f+'.pt'),map_location='cpu',weights_only=True)
    x,y=read(a),read(b)
    assert x['voc']==y['voc']
    for k,w in x['models'].items():
        for name,v in w.items():assert t.equal(v,y['models'][k][name]),(k,name)
for s in [17,53]:
    for l in ['0.012','0.006']:
        for key in ('ptrClosedMask','ptrKeyRule'):same(f'rep_ptrMask_{s}_{l}',f'rep_{key}_{s}_{l}')
same('dev_ptrMask_17_0.012','rep_ptrMask_17_0.012')
print('same weights and vocabulary verified × 9')
n=768
for task in ('ask','write'):
    assert learn.build('cfboth',n)[task][0]==learn.build('unpaired',n)[task][0]
    assert len(learn.build('cnn',n)[task][0])==len(learn.build('cfboth',n)[task][0])==768
    v=train.data()[1]
    a,b,c=[pointer.tagged(task,n,reg,v) for reg in ('plain','mask','random')]
    assert all(t.equal(a[i],b[i]) and t.equal(a[i],c[i]) for i in (1,2))
    assert t.equal((a[0]!=b[0]).sum(1),(a[0]!=c[0]).sum(1))
    print(task,'equal target rows and corruption counts',int((a[0]!=b[0]).sum()))
print('counterfactual row checks')
q=train.examples()[1]
assert all(z[1]!=(0,1,0) for z in q)
print('training MPM 0, PMP',sum(z[1]==(1,0,1) for z in q),'mirror edits',sum(learn.askflip(z)[1]!=z[1] for z in q[::2]))
print('shorter alternative cases',sum(learn.teach(f,c,i,'shortest')!=learn.teach(f,c,i,'longest') for i,(f,c) in enumerate(train.examples()[0])))
