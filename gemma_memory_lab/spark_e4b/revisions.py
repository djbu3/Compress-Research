"""Prospective history invariance screen. Projection is independent of every question."""
from dataclasses import dataclass
from collections import defaultdict
import random
import re
from jobs import submit

SCREEN=102715
VALIDATION=683459
SYSTEM=("Audit the supplied archive. Each reference is a different booking. For each reference and field, "
        "use its highest numbered version, irrespective of arrival order. A line updates just the fields "
        "it shows. Paid bookings count, provisional ones do not. No other bookings exist.")


def project(lines):
    """Fold public reports by stable reference and field. No question, target or labels."""
    fields=defaultdict(dict)
    for line in lines:
        key,version,*claims=line.split(" | ")
        v=int(version.removeprefix("v"))
        for claim in claims:
            attr,value=claim.split("=",1)
            old=fields[key].get(attr)
            if old and v==old[0] and value!=old[1]:
                raise ValueError("conflicting values with the same version")
            if not old or v>old[0]:
                fields[key][attr]=(v,value)
    return [" | ".join([key,"v0",*(a+"="+v for a,(_,v) in fields[key].items())])
            for key in fields]


def ordered(lines):
    def key(row):
        ref,version,_=row.split(" | ",2)
        return (ref,int(version[1:]))
    return sorted(lines,key=key)


@dataclass(frozen=True)
class Case:
    block:int
    layout:str
    history:str
    task:str
    gold:tuple
    obsolete:tuple
    prompt:list


def make(seed=SCREEN,n=12):
    rng=random.Random(seed)
    cases=[]
    for block in range(n):
        person,other=rng.sample("Anya Nila Louis Lara Saul Imani Talin Axel Soma Leon Jia Pia".split(),2)
        d,e=rng.sample(range(10,29),2)
        attr=("customer","service day","status")
        yes=(person,f"June {d}","paid")
        no=(other,f"June {e}","provisional")
        ids=rng.sample(range(111,990),12)
        fees=rng.sample(range(11,98),12)
        axes=list(range(3))*4
        rng.shuffle(axes)
        k=rng.choice((3,4,5,7,8,9))
        winners=set(rng.sample(range(12),k))
        target=tuple(sorted(ids[i] for i in winners))
        foil=tuple(sorted(set(ids)-set(target)))
        while sum(fees[i] for i in winners)*2==sum(fees):
            fees=rng.sample(range(11,98),12)
        changes=[(i,v) for i in range(12) for v in range(1,4)]
        rng.shuffle(changes)
        focus=f"paid bookings for {person} with service day June {d}"
        questions={"sum":("Return only the integer.",f"What was the sum of the fees for all {focus}?"),
                   "codes":("Return only the reference numbers, separated by commas.",
                            f"Which references were {focus}?")}
        snapshot=None
        for old in ("aligned","crossed"):
            lines=[]
            amendment={}
            for i,(ref,fee,j) in enumerate(zip(ids,fees,axes,strict=True)):
                hit=i in winners
                a,b=(yes[j],no[j]) if hit else (no[j],yes[j])
                seq=(a,b,b,a) if old=="aligned" else (b,a,b,a)
                record=list(yes)
                record[j]=seq[0]
                lines.append(" | ".join([str(ref),"v0",*(f"{u}={z}" for u,z in zip(attr,record,strict=True)),
                                         f"fee={fee}"]))
                for v in range(1,4):
                    amendment[i,v]=f"{ref} | v{v} | {attr[j]}={seq[v]}"
            lines.extend(amendment[k] for k in changes)
            plain=project(lines)
            if snapshot is None:
                snapshot=plain
            assert snapshot==plain
            for layout,rows in [("arrival",lines),("grouped",ordered(lines)),("folded",plain)]:
                if layout=="folded" and old=="crossed":
                    continue
                for task,(fmt,q) in questions.items():
                    prompt=[SYSTEM+" "+fmt,"\n".join(rows)+"\n"+q]
                    cases.append(Case(block,layout,old if layout!="folded" else "shared",task,target,foil,prompt))
    rng.shuffle(cases)
    assert len({c.prompt[1] for c in cases})==len(cases)
    return cases


def amount_map(prompt):
    return {int(k):int(v) for k,v in re.findall(r"^(\d+) \| .*fee=(\d+)$",prompt[1],re.M)}


def answer(prompt,task,row):
    if row["status"]!="ok":
        return None
    text=row["text"].strip(" .\t\n*")
    if task=="sum":
        return int(text) if re.fullmatch("[0-9]{1,6}",text) else None
    if not re.fullmatch(r"[0-9]+(?:\s*,\s*[0-9]+)*",text):
        return None
    ids=tuple(sorted(int(s) for s in text.split(",")))
    if len(set(ids))!=len(ids) or not set(ids)<=amount_map(prompt).keys():
        return None
    return ids


if __name__=="__main__":
    submit("g","revisions",[c.prompt for c in make()])
