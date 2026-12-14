"""Can two other readings of a fixed evidence set forecast chronological failures?"""
from collections import Counter,defaultdict
from pathlib import Path
import re
import random
from panels import HERE,assemble,catalog,digest,timeline,expand_links,READ,wi
from arms import question
from jobs import submit,get
from natural_ops import save

SEED=872610
ARMS=("chrono","first","last","only")
EXCLUDED=re.compile(r"\b(how many|how much|number of|count|total|sum|more than|fewer than)\b",re.I)


def family(q):
    if re.search(r"\b(when|date|time|earlier|later|before|after|first|last|ago|previous|next|long)\b",q,re.I):
        return "time"
    if re.search(r"\b(who|whose|where|which|whom)\b",q,re.I):
        return "identity_or_place"
    if re.search(r"\b(why|how|would|should|could|recommend|advice)\b",q,re.I):
        return "reason_or_advice"
    return "detail"


def layouts(r,bank):
    q=r["question"]
    view,order,_=assemble(q,r.get("question_date"),bank)
    ids=wi.focus(view["arms"]["linked"],bank,q) if r["benchmark"]=="longmemeval" else expand_links(
        bank,expand_links(bank,order[:16]))
    groups=defaultdict(list)
    for i in sorted(set(ids)):
        groups[bank[i]["metadata"]["session"]].append(i)
    if len(groups)<3:
        return
    rank={i:n for n,i in enumerate(order)}
    ranked=sorted(groups.values(),key=lambda g:min(rank.get(i,len(order)+i) for i in g))
    # Never let the forecast take an exact copy of the reference layout.
    sections=[timeline(g,bank) for g in ranked]
    chrono=timeline(ids,bank)
    if chrono in ("\n".join(sections),"\n".join(reversed(sections))):
        sections[1],sections[2]=sections[2],sections[1]
    first,last="\n".join(sections),"\n".join(reversed(sections))
    assert len({first,last,chrono})==3
    assert Counter(first.splitlines())==Counter(last.splitlines())==Counter(chrono.splitlines())
    prompts={k:[READ,s+"\n\n"+question(view)] for k,s in zip(ARMS,(chrono,first,last,sections[0]),strict=True)}
    item=dict(question=q,date=view["date"],sessions=len(groups),family=family(q),
              arms={"full":list(ids),"only":ranked[0]})
    return item,prompts


def create():
    used=set(sum([get(HERE/(k+"_ids.json")) for k in ("dev","reserved","sets","count","ops","extra")],[]))
    entries=[(r,f) for r,f in catalog() if digest(r["qid"]) not in used and not EXCLUDED.search(r["question"])]
    lo=sorted({r["group_id"] for r,f in entries if r["benchmark"]=="locomo"},key=lambda s:digest(str(SEED)+s))
    assert len(lo)==10
    rows=[]
    targets=[]
    seq=[]
    count=Counter()
    for r,f in sorted(entries,key=lambda pair:digest(str(SEED)+pair[0]["qid"])):
        name=r["benchmark"]
        split="fit" if (r["group_id"] in lo[:4] if name=="locomo" else count[name,"fit"]<40) else "test"
        if count[name,split]>=(40 if split=="fit" else 80):
            continue
        packet=layouts(r,get(f))
        if not packet:
            continue
        item,prompts=packet
        count[name,split]+=1
        seq.extend((len(rows),k,v) for k,v in prompts.items())
        rows.append(dict(item,split=split))
        targets.append({k:r.get(k) for k in ("qid","group_id","benchmark","gold","rubric")})
    print(count,Counter(v["family"] for v in rows))
    assert len(rows)==240
    assert len({t["qid"] for t in targets})==len(rows)
    save(HERE/"transport_ids.json",[digest(t["qid"]) for t in targets])
    save(Path("transport.json"),rows)
    save(Path("transport_targets.json"),targets)
    random.Random(SEED).shuffle(seq)
    save(Path("transport_indices.json"),[[i,k] for i,k,v in seq])
    submit("g","transport",[v for i,k,v in seq])


if __name__=="__main__":
    create()
