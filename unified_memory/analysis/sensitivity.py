"""Reader selection criteria and paired policy diagnostics, no inference."""
from lib import *
import sys
def run(m):
    a=rows(f'results/{m}_cases.csv');T=[];D=[]
    for (k,),x in group(a,'method').items():
        y=[v for v in x if v['answerable']=='1' and v['kind']!='clarified']
        assert len(y)==76
        for panel in ('positive','transfer','revision','resolved'):
            f=[v for v in y if panel=='positive' or (v['h'][0]=='t' if panel=='transfer' else v['kind']==panel)]
            def commit(r):return r['want']!='EDIT' or r['commit']=='1'
            exact=sum(int(r['joint']) for r in f)
            loose=sum(r['contain']=='1' and r['content']=='1' and commit(r) for r in f)
            grounded_contains=sum(r['contain']=='1' and r['content']=='1' and commit(r) and r['adequate']=='1' and r['stored']=='1' for r in f)
            support=sum(int(r['adequate']) for r in f)
            safe=sum(int(r['joint_safe']) for r in f)
            T.append(dict(method=k,panel=panel,n=len(f),content=sum(int(r['content']) for r in f),exact=exact,loose=loose,extra=loose-exact,support=support,safe=safe,grounded_contains=grounded_contains))
        b={r['id']:r for r in x}
        amb=[r for r in x if r['kind']=='ambiguous']
        for ending in ('x','y','z'):
            u=[b[r['h']+ending] for r in amb]
            D.append(dict(method=k,version=ending,n=len(u),ask=sum(int(z['ask']) for z in u),commit=sum(int(z['commit']) for z in u),
                content=sum(z['commit']=='1' and z['content']=='1' for z in u) if ending!='x' else None,
                strict=sum(int(z['update']) for z in u) if ending!='x' else None,
                effective_questions=16 if ending=='z' else 0,
                avg_tokens=avg(int(z['inputs'])+int(z['outputs']) for z in u)))
    table(f'results/{m}_sensitivity.csv',T);table(f'results/{m}_disclosure.csv',D)
def audit():
    key=rows('results/paths_map.csv')
    z=rows('data/paths_audit.csv');r={x['sample']:x for x in z}
    assert len(r)==len(z)==len(key)==48
    d=[dict(**x,**{k:r[x['sample']][k] for k in ('grade','reason')}) for x in key]
    assert all(row['grade'] in ('minimal','extra','insufficient') for row in d)
    table('results/paths_checked.csv',d)
    for k,t in group(d,'cls').items():print(k,Counter(x['grade'] for x in t))
if __name__=='__main__':
    for m in sys.argv[1:]:
        if m=='audit':audit()
        else:run(m)
