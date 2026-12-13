"""Check my own blind packet view coverage and syntactic evidence redundancy."""
from pathlib import Path
import shlex
from collections import Counter
root=Path(__file__).resolve().parent
log=[shlex.split(s) for s in (root/'commands.txt').read_text().splitlines() if s.startswith("python3 extended/reviewer_C/view.py")]
for n in ("47","48","44"):
    base=root.parent/("conv-"+n)
    total=Counter()
    for p in list("ABCDEF")+["facts"]:
        count=len((base/(p+".txt")).read_text().splitlines())
        viewed=set()
        for _,_,conv,which,*args in log:
            if n!=conv or which!=p: continue
            start,end=map(int,args or (1,count))
            viewed.update(range(start,end+1))
        if n=="47" and p=="facts" and 'cat extended/conv-47/facts.txt' in (root/'commands.txt').read_text().splitlines():
            viewed.update(range(1,count+1))
        assert viewed==set(range(1,count+1)),(n,p)
        if p=="facts":
            total["facts"]=count
            continue
        total["memlines"]+=count
        for pair in (root/(n+p+".txt")).read_text().split():
            atom,items=pair.split(":")
            seen=[]
            for group in items.split(","):
                neg=group.startswith("!")
                ids=frozenset(map(int,group.lstrip("!").split("+")))
                assert min(ids)>0 and max(ids)<=count
                for polarity,previous in seen:
                    if neg==polarity and (ids<=previous or previous<=ids):
                        print(n,p,"Redundant",atom,items)
                seen.append((neg,ids))
            total["positive"]+=int(any(not neg for neg,_ in seen))
            total["negative"]+=int(any(neg for neg,_ in seen))
            total["alternate"]+=int(len(seen)>1)
            total["multiline"]+=int(any(len(ids)>1 for _,ids in seen))
            total["spans"]+=len(seen)
    print(n,dict(total))
