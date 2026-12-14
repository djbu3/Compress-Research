"""Hold the indexed decision fixed. Preserve actual record timestamps in all controls."""
from collections import Counter
import re
import random
from jobs import submit,result,get
from board import identity
from witnesses_count import material,SHARE
from localize import natural

SEED=413811


def views(text,records):
    header=text.split("[1] ",1)[0]
    segment=0
    parts=[]
    for j,r in enumerate(records,1):
        body,sep,new=r.partition("\nConversation reported ")
        parts.append((segment,header,f"[{j}] "+body))
        if sep:
            header="\nConversation reported "+new
            segment+=1
    assert "".join((head if i==0 or parts[i-1][0]!=s else "")+v
                   for i,(s,head,v) in enumerate(parts))==text.rsplit("\n\nQuestion: ",1)[0]
    return parts


def inputs():
    rng=random.Random(SEED)
    prompts=[]
    info=Counter()
    for text,records,q in material():
        parts=views(text,records)
        question=text.rsplit("\n\nQuestion: ",1)[1]
        for i,(segment,h,v) in enumerate(parts):
            cluster=[k for k,p in enumerate(parts) if p[0]==segment]
            candidates=[k for k in range(len(parts)) if k!=i]
            # Size matched subset of the same conversation. It may share neighbors by chance.
            neutral=sorted([i,*rng.sample(candidates,len(cluster)-1)])
            info.update(decisions=1,same_subset=int(cluster==neutral),alone=int(len(cluster)==1))
            for slots in (cluster,neutral):
                view=""
                prev=None
                for k in slots:
                    sid,stamp,body=parts[k]
                    if sid!=prev:
                        view+=stamp
                    view+=body
                    prev=sid
                prompts.append([SHARE,view+"\n\nQuestion: "+question+
                    f"\n\nReturn just the contribution from record [{i+1}]."])
    return prompts,info


def evaluate():
    data,stats=inputs()
    identity("g","session_scope")
    assert get("g/session_scope.job")=={"seed":17,"inputs":data}
    rows=result("g","session_scope")
    assert natural()==get("g/local_turn.job")["inputs"]
    arms={}
    for name,values in [("session",rows[::2]),("random",rows[1::2])]:
        votes=iter(values)
        out=[]
        for text,records,q in material():
            raw=[next(votes) for _ in records]
            readings=[x.get("text","").strip(" .*\n").lower() for x in raw]
            valid=all(x["status"]=="ok" for x in raw) and all(re.fullmatch(r"zero|\d{1,9}",v) for v in readings)
            out.append(dict(status="ok",text=str(sum(0 if v=="zero" else int(v) for v in readings)))
                       if valid else dict(status="incomplete"))
        assert next(votes,None) is None
        arms[name]=out
    return arms,stats


if __name__=="__main__":
    prompts,info=inputs()
    print(info)
    submit("g","session_scope",prompts)
