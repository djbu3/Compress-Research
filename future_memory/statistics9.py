from lib9 import *
D=[]
for f in sorted(Path('results/transfer').glob('*.json.gz')):D.extend(read(f))
# Seeds reused across cells, resample entire blocks, not individual probes.
rows1=[]
for name,criteria,fn in [
    ('predictive improvement local',lambda x:x['mode']=='local',lambda r:r['iid_error']-r['abs_error']),
    ('random third minus pair',lambda x:x['k']==2,lambda r:r['third']-r['usable']),
    ('best third minus random',lambda x:x['k']==2,lambda r:r['best']-r['third']),
    ('even worse third minus pair',lambda x:x['k']==2,lambda r:r['both']-r['usable'])]:
    a=[x for x in D if criteria(x)]
    rows1.append(dict(name=name,**interval([avg(fn(z) for z in x) for k,x in group(a,'seed').items()])))
for mode in ['iid','local']:
    a=[r for r in D if r['mode']==mode]
    print(mode,means(a,'predicted estimate usable abs_error iid_error'))
print('pair refs',means([r for r in D if r['k']==2],'usable third best both'))
for x in rows1:print(x)
table('results/transfer/intervals.csv',rows1)
x=rows('results/ranked.csv')
for split in ['collision','transfer']:
    y=[z for z in x if z['split']==split]
    for cut in [.25,.5]:
        a=[z for z in y if float(z['usable'])>=cut]
        print(split,cut,'n',len(a),'wins',sum(float(z['saving_with_delta'])>0 for z in a))
