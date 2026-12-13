"""Direct reading of addenda on the original graph panel. Never supplies training data."""
from views import *
from learn import syn
from preserve import choose
def labels(k):return ''.join(Path(f'audit/{k}.labels').read_text().split())
def batch(n,methods):
    a=labels('graph_a');b=labels('graph_b');assert len(a)==len(b)==160
    pool={s['id']:s for s in syn('transfer')};bag=[];offset=0
    for d in read('audit/graph.json'):
        s=pool[d['id']];assert d['draft']==s['event']
        for k in methods:
            lines,idx,_,_=choose(s,k,50)
            items=[dict(id=d['id'],global_i=offset+i,method=k,i=i,claim=u,A=a[offset+i],B=b[offset+i],direct=int(s['facts'][i]['turn'] in idx)) for i,u in enumerate(d['claims']) if a[offset+i]+b[offset+i]!='EE']
            bag.append((sha('ambiguity53/'+d['id']+k),lines,items))
        offset+=len(d['claims'])
    txt='';keys=[]
    for i,(_,lines,items) in enumerate(sorted(bag)):
        txt+='\n\n#'+str(i+1)+' REPORT\n'+'\n'.join(lines)+'\nCLAIMS\n'+'\n'.join(str(j+1)+' '+t['claim'] for j,t in enumerate(items))+'\n'
        keys+=items
    name='repair'+n
    root=Path('audit',name+'.txt')
    print(n,len(bag),len(keys))
    if not root.exists():root.write_text(txt)
    assert txt==root.read_text()
    if not root.with_suffix('.labels').exists():return []
    for v,c in zip(keys,labels(name),strict=True):
        assert c in 'EMC'
        v.update(new=c)
    return keys
def main():
    z=[]
    for k,arms in [('a',['E3','E5R']),('b',['Graph','Long']),('c',['E5','E1'])]:
        if k=='c' and not Path('models/E5.json').exists():continue
        z.extend(batch(k,arms))
    out=[]
    for (m,),g in group(z,'method').items():
        u=[v for v in g if 'E' not in v['A']+v['B']]
        out.append(dict(method=m,n=len(u),direct=sum(r['direct'] for r in u),resolved=sum(r['new']=='E' for r in u),clash=sum(r['new']=='C' for r in u),resolved_direct=sum(r['direct'] and r['new']=='E' for r in u),disputed=len(g)-len(u),disputed_yes=sum('E' in r['A']+r['B'] and r['new']=='E' for r in g)))
    if z:table('audit/repair.csv',z);table('tables/direct.csv',out)
if __name__=='__main__':main()
