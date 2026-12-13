"""Shuffle and hide all corpus keys and labels before the independent blind read."""
from fewrel import *
def audit_rows():
    return sorted(panel()[0],key=lambda x:digest('structures-blind-v1/'+x[0]))[:30]
if __name__=='__main__':
    import sys
    rows=audit_rows()
    assert digest(serialize(panel()[0]))==(D/'panel.sha256').read_text().strip()
    if sys.argv[1]=='blind':
        for i,(_,t,_,_) in enumerate(rows,1):
            print('%02d'%i,t.replace('@','@A',1).rsplit('@',1)[0]+'@B'+t.rsplit('@',1)[1])
    if sys.argv[1]=='check':
        import csv
        labels=list(csv.DictReader(open(D/'judgments.csv')))
        assert len(labels)==len(rows)
        c=Counter()
        for i,((key,t,y,pid),r) in enumerate(zip(rows,labels,strict=True),1):
            assert int(r['idx'])==i and r['child'] in ('A','B','?')
            u=r['child']
            category='unclear' if u=='?' else 'correct' if y==(u=='A') else 'disagree'
            c[category]+=1
            print(i,key,y,category)
        print(c)
