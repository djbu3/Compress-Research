"""Generator invariants. No hidden world is instantiated by this script."""
from collections import Counter
from datetime import date
from itertools import product
from time import perf_counter
import re, signal
import world
def validate(s,q):
    facts=set(f for row in s for f in row)
    assert len(facts)==146 and sum(map(len,s))==158
    assert len(s)==12 and all(s)
    seen=set()
    for row in s:
        new=set(row)-seen
        assert len({f[3] for f in new})==1
        assert not seen or max(f[3] for f in seen)<min(f[3] for f in new)
        for f in row:
            assert date.fromisoformat(f[3])
            assert world.parse(world.render(f))==f
        seen.update(row)
    assert len(q)==len(set(u[0] for u in q))==40
    assert Counter(z[1] for z in q)==dict(one=10,multi=10,time=10,open=10)
    names={f[0] for f in seen}
    assert len(names)==10
    for person in names:
        mine=[f for f in facts if f[0]==person]
        assert len({f[2] for f in mine if f[1]=='base'})==3
        assert len({f[2] for f in mine if f[1]=='visits'})==3
        assert len({f[4] for f in mine if f[1]=='visits'})==3
        chosen={f[2] for f in mine if f[1] in ('mentor','partner')}
        assert len(chosen)==2 and person not in chosen and chosen<=names
    multi_session=0
    for query,tag,paths,answer in q:
        assert answer.lower() not in query.lower() and paths
        anchors=[p for p in names if re.search(r'\b'+p+r'\b',query)]
        assert len(anchors)==1, (query,anchors)
        for salt in (1,5):
            text=world.rephrase(query,salt)
            assert answer.lower() not in text.lower() and query!=text
            assert re.findall(r'\d{4}-\d\d-\d\d',query)==re.findall(r'\d{4}-\d\d-\d\d',text)
            assert anchors==[p for p in names if re.search(r'\b'+p+r'\b',text)]
            for stem,syn in (('mentor','adviser'),('project partner','project collaborator')):
                assert query.count(stem)==text.count(stem)+text.count(syn)
        assert len(paths)==len(set(map(tuple,paths)))
        for path in paths:
            assert len(set(path))==len(path) and set(path)<=facts
            assert len(path) in dict(one=(1,),multi=(2,3),time=(2,3),open=(1,2))[tag]
            cur=anchors[0]
            for a,r,b,t,h in path:
                assert a==cur
                if r in ('mentor','partner'):
                    assert h=='confirmed' and b!=a and b!=anchors[0]
                    assert ('mentor' if r=='mentor' else 'partner') in query
                    cur=b
            if tag=='time':
                x,y=path[-2:]
                assert x[1]==y[1]=='base' and x[3]<y[3]
                assert x[3] in query and y[3] in query and x[2]+' then '+y[2]==answer
            else:
                assert path[-1][2]==answer
                if path[-1][1]=='visits':
                    assert {'possible':'considering','denied':'rule out','confirmed':'actually'}[path[-1][4]] in query
        # Independently reconstruct every valid report-date variant.
        variants=[]
        for ref in paths[0]:
            variants.append([f for f in facts if f[:3]==ref[:3] and f[4]==ref[4] and (f[1]!='base' or f[3]==ref[3])])
        assert set(product(*variants))==set(map(tuple,paths))
        if tag in ('multi','time') and all(len({f[3] for f in path})>1 for path in paths):multi_session+=1
    assert multi_session>=10
    return multi_session
if __name__=='__main__':
    signal.alarm(7)
    t=perf_counter()
    spans=[]
    for family in world.DEV:
        for seed in (17,65,1101,2000,2001):
            obj=world.make(seed,family)
            assert obj==world.make(seed,family)
            spans.append(validate(*obj))
    print('dev histories',len(spans),'time & multi across >1 dates',sum(spans),'of',20*len(spans),'elapsed s',round(perf_counter()-t,4))
