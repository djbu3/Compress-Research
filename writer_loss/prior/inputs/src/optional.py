from compare import *
import random
def rows(folder,h,a,r):
    p=Path('tables',folder,'audit',h,a,r+'.jsonl.gz')
    with gzip.open(p,'rt') as f:return {x[0]:x for x in map(json.loads,f)}
def work(mode):
    out=[];root=Path('extension');root.mkdir(exist_ok=True)
    for h in TEST:
        cards=[]
        ref=read(BASE/'audit/sets'/f'conv-{h}.json')
        sample=sorted([it for it in ref['panel'] if it['kind']=='positive'],key=lambda it:sha(f"17/audit/{h}/{it['qid']}"))[:10]
        for name,rank in [('raw_all','lexpair32'),('atom_all','pair96'),('event_all','pair96')]:
            x=read(f'snap/{h}/{name}.json')['records']
            res=rows('match_ext_test',h,name,rank)
            for it in sample:
                j=it['qid'];t=res[j];i=t[-1][:t[6][6]]
                claim=' OR '.join(' + '.join(ref['atoms'][y] for y in g['atoms']) for g in it['paths'])
                cards.append([name,rank,j,t[4][7],claim,'\n'.join(x[y] for y in sorted(i))])
        random.Random(77+int(h)).shuffle(cards)
        body=''.join(f'\n#{j+1}. NEED {c[4]}\n{c[5]}\n' for j,c in enumerate(cards))
        if mode=='prep':(root/f'{h}.txt').write_text(body)
        else:
            assert body==(root/f'{h}.txt').read_text()
            code=''.join((root/f'{h}.labels').read_text().split());assert len(code)==len(cards) and set(code)<=set('EMC')
            for j,(a,r,q,v,*_) in enumerate(cards):out.append(dict(h=h,q=q,card=j+1,arm=a,rank=r,initial=v,second=code[j]))
    if out:
        table(root/'checks.csv',out)
        for k,g in group(out,'arm rank').items():print(k,collections.Counter((r['initial']=='E',r['second']=='E') for r in g))
if __name__=='__main__':work(sys.argv[1])
