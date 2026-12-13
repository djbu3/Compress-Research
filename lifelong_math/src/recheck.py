from envstudy import *
from replay import construct,view,key
import random
def packet(h,mode):
    cards=[];notes=[];ref=read(BASE/'audit/sets'/f'conv-{h}.json');qs=[r for r in ref['panel'] if r['kind']=='positive']
    sample=sorted(qs,key=lambda r:sha('audit-math/'+h+'/'+str(r['qid'])))[:8]
    for m in ['diverse','signed','neighbor']:
        s=view(h,'event',m,construct(h,'event',3000,m,0))
        records={x[0]:x for x in gzrows('audit/hold/'+key(h,'event',3000,m,0)+'_hy.gz')}
        for q in sample:
            t=records[q['qid']];w=t[-1][:t[6][6]]
            fact=' OR '.join(' AND '.join(ref['atoms'][i] for i in v['atoms']) for v in q['paths'])
            text='\n'.join(s['records'][i] for i in sorted(w))
            cards.append([t[0],m,t[4][7],fact,text])
    random.Random(140+int(h)).shuffle(cards)
    out=''.join(f'\n#{k+1}. NEED {r[3]}\n{r[4]}\n' for k,r in enumerate(cards))
    path=Path('review',h+'.txt')
    if mode=='prepare':path.write_text(out)
    else:
        assert path.read_text()==out
        code=''.join(path.with_suffix('.labels').read_text().split())
        assert set(code)<=set('MEC') and len(code)==24
        for k,(i,m,s,_,_) in enumerate(cards):notes.append(dict(h=h,q=i,method=m,card=k+1,first=s,second=code[k],agree=int((s=='E')==(code[k]=='E'))))
    return notes
if __name__=='__main__':
    g=sum([packet(h,sys.argv[1]) for h in ids(sys.argv[2])],[])
    if g:table('tables/checks.csv',g)
