"""Post-hoc consistency check using the earlier sample's independently stated required premises."""
from analytic import *
import re
def audit():
    verify(SOURCE,SOURCE_SHA);tok=Tokenizer.from_file(str(TOKENIZER))
    premises={}
    for row in (OLD/'offline/facts.txt').read_text().splitlines():
        i,raw=row.split(' ',1)
        if raw.startswith('X '):continue
        claim=re.sub(r'(^| \|\|? )\d+\.\d+(?:[/,]\d+\.\d+)* ',r'\1',raw).replace(' || ',' OR ').replace(' | ',' AND ')
        premises[int(i)]=claim
    assert len(premises)==19
    spans_by_j={r['case']:r for r in spans('test')}
    content={};key=defaultdict(list)
    with SOURCE.open('rb') as src:
        for j,lab,x,status in classified('test'):
            if status!='eligible' or j not in premises:continue
            m,t=marks(lab,x['order']);sizes=load(f'runs/shape/{j}.json')['blocks'];off=np.cumsum([0]+sizes)
            session=[s for s,n in enumerate(sizes) for i in range(n)]
            marked={int(off[s])+v for s,v in m}
            blocks,_=schedule(read(src,spans_by_j[j]))
            text=[t for s in blocks for t in s]
            results=load(f'runs/ranked/{j}.json')['results']
            for mode in ('full','independent','session'):
                z=results[mode if mode=='full' else mode+':0.5:0']
                idx=z[3][:z[4][6]];response=''.join(text[i] for i in idx)
                assert length(tok,response)==z[5][6]<=256
                digest=hashlib.sha256(f'3721|extra|{j}|{response}'.encode()).hexdigest()
                key[digest].append(dict(case=j,arm=mode,marked=int(marked<=set(idx)),sessions=int(set(t)<={session[i] for i in idx})))
                content[digest]=premises[j]+'\n'+(response or '[empty]\n')
    cards=sorted(key)
    out=''.join(f'\n#{i+1}. NEED {content[d]}' for i,d in enumerate(cards))
    p=Path('audit');p.mkdir(exist_ok=True)
    if (p/'labels.txt').exists():assert out==(p/'cards.txt').read_text()
    (p/'cards.txt').write_text(out)
    dump('runs/audit_key.json',[key[d] for d in cards])
    print('readings',len(cards),'histories',sum(map(len,key.values()))//3)
def check():
    preds=''.join(Path('audit/labels.txt').read_text().split());key=load('runs/audit_key.json')
    assert len(preds)==len(key) and set(preds)<=set('EMC')
    out=[dict(card=i+1,status=preds[i],**r) for i,rows in enumerate(key) for r in rows]
    save('audit',out)
    for (a,),g in group(out,'arm'):
        print(a,len(g),Counter(t['status'] for t in g),'marked',sum(i['marked'] for i in g),'sessions',sum(i['sessions'] for i in g))
        print('false positives among proxies',sum(i['marked'] and i['status']!='E' for i in g),sum(i['sessions'] and i['status']!='E' for i in g))
if __name__=='__main__':(audit if sys.argv[1]=='generate' else check)()
