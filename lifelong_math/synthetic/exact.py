"""Small controlled cases with independent analytical answers."""
from collections import defaultdict
from itertools import combinations, product
from math import comb,prod
from pathlib import Path
import csv

def table(name,rows):
    with Path('results',name+'.csv').open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def storage():
    units=tuple(range(12))
    groups={'records':[set([u]) for u in units],
            'local':[{i,i+1} for i in range(0,12,2)],
            'shift':[{i,(i+1)%12} for i in range(1,12,2)]}
    layouts={'one':[(0,)],'local_and':[(0,1)],'apart_and':[(0,4)],'local_or':[(0,),(1,)],'apart_or':[(0,),(4,)],
             'local_three':[(0,1,2)],'apart_three':[(0,4,8)],'local_four':[(0,1,2,3)],'apart_four':[(0,2,4,6)],
             'alternatives':[(0,1),(4,5)]}
    out=[]; vals={}
    for m in range(1,6):
        p=m/6
        for name,gs in groups.items():
            n=len(gs);j=m if n==6 else m*2
            for mode in ('fixed','coin'):
                allowed=[(set().union(*(gs[t] for t in z)),1/comb(n,j) if mode=='fixed' else p**b*(1-p)**(n-b))
                         for b in ([j] if mode=='fixed' else range(n+1)) for z in combinations(range(n),b)]
                assert abs(sum(v for g,v in allowed)-1)<1e-10
                assert abs(sum(v*len(g) for g,v in allowed)-2*m)<1e-10
                for a in units:assert abs(sum(v for g,v in allowed if a in g)-p)<1e-10
                for layout,ways in layouts.items():
                    paths=[set(y) for y in ways]
                    estimate=sum(prob for sel,prob in allowed if any(y<=sel for y in paths))
                    analytic=0
                    for b in range(1,len(ways)+1):
                        for joint in combinations(paths,b):
                            must=set().union(*joint)
                            r=sum(bool(g&must) for g in gs)
                            val=p**r if mode=='coin' else comb(j,r)/comb(n,r)
                            analytic+=(-1)**(b+1)*val
                    assert abs(estimate-analytic)<1e-10
                    vals[m,mode,name,layout]=analytic
                    out.append(dict(storage=2*m,marginal=p,mode=mode,groups=name,query=layout,
                                    mean_storage=2*m,variance_storage=(len(gs[0])**2*n*p*(1-p) if mode=='coin' else 0),
                                    subsets=len(allowed),enumeration=estimate,formula=analytic))
        for a,b in [('local_and',1),('apart_and',-1),('local_or',-1),('apart_or',1)]:
            assert b*(vals[m,'fixed','local',a]-vals[m,'fixed','records',a])>0
        for rho in [0,.05,1/11,.15,.25,.5,.75,1]:
            score=lambda g:rho*vals[m,'fixed',g,'local_and']+(1-rho)*vals[m,'fixed',g,'apart_and']
            assert abs(score('local')-score('records')-p*(1-p)*(6/5)*(rho-1/11))<1e-10
    table('survival',out)
    print('verified',len(out),'enumerations')

def subs(seq):
    return [frozenset(z) for k in range(min(len(seq),2)+1) for z in combinations(sorted(seq),k)]
def dynamic():
    first=subs('ABC')
    u=lambda s:5*int('A' in s)+3*int('B' in s)+2*int('C' in s)
    def imm(s,event):
        return int({'C','D'}<=s) if event else int('A' in s)
    table_rows=[]
    for i in range(21):
        p=i/20
        values={}
        direct=[]
        for s in first:
            zero=subs(s);one=subs(s|{'D'})
            f0=max(imm(g,False) for g in zero)
            f1=max(imm(g,True) for g in one)
            values[s]=2*u(s)+(20-i)*f0+i*f1
            for s0,s1 in product(zero,one):
                direct.append((2*u(s)+(20-i)*imm(s0,False)+i*imm(s1,True),s,s0,s1))
        myopic=max(first,key=u)
        dp=max(first,key=values.get)
        assert values[dp]==max(r[0] for r in direct)
        assert dp==frozenset('AB' if i<=2 else 'AC')
        table_rows.append(dict(probability=p,policies=len(direct),myopic=''.join(sorted(myopic)),
                               dynamic=''.join(sorted(dp)),myopic_value=values[myopic]/20,dp_value=values[dp]/20,
                               regret=(values[dp]-values[myopic])/20))
    table('dynamic',table_rows)
    print('verified',len(table_rows),'finite-horizon scenarios')

if __name__=='__main__':storage();dynamic()
