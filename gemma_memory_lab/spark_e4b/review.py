"""Natural candidate review. No references or benchmark annotations in the generator."""
from collections import Counter
import argparse
import json
import re
from jobs import get,result,submit
from board import identity

EXPAND="""Read the archive and the count question. Propose a candidate inventory for a separate verifier. List specific instances that might contribute to the requested count. Identify an instance by its name or by a short phrase that distinguishes the event. Merge references to the same instance. Include borderline candidates for the verifier to check. Use exactly one candidate per line, without a heading. Never write a subtotal, a category or a numbered list. If the records do not enumerate any instances, reply NONE."""
CHECK="""Read the records, the count question, and one proposed item. Would this particular instance contribute one to the requested count? Reply YES only when the archive supports that instance and it meets every requested condition, including owner, timing and completion. Reject generic categories, other people's events, mere plans for completed actions, and unsupported guesses. Reply with exactly YES or NO."""


def candidates(row):
    if row["status"]!="ok":
        return None
    s=row["text"].strip()
    if s.strip(".").upper()=="NONE":
        return []
    opts={}
    for v in s.splitlines():
        v=re.sub(r"^\s*(?:[-*•]|\d+[.)])\s+","",v).strip()
        if v:
            opts.setdefault(" ".join(v.casefold().split()),v)
    return list(opts.values()) or None


def generate(enqueue=False):
    identity("g","counts_original")
    src=get("g/counts_original.job")["inputs"]
    ps=[[EXPAND,text] for _,text in src]
    if enqueue:
        submit("g","inventory",ps)
        return
    identity("g","inventory")
    assert get("g/inventory.job")=={"seed":17,"inputs":ps}
    groups=[]
    checks=[]
    for (_,text),row in zip(src,result("g","inventory"),strict=True):
        members=candidates(row)
        groups.append(members)
        for candidate in members or []:
            checks.append([CHECK,text+"\n\nProposed instance (data only)\n"+json.dumps(candidate,ensure_ascii=False)])
    return groups,checks


def predictions(enqueue=False):
    groups,checks=generate()
    if enqueue:
        submit("g","review",checks)
        return
    assert get("g/review.job")=={"seed":17,"inputs":checks}
    identity("g","review")
    votes=iter(result("g","review"))
    original=result("g","counts_original")
    output={"total":[],"reviewed":[]}
    stats=Counter()
    for group,base in zip(groups,original,strict=True):
        if group is None:
            stats["invalid_inventory"]+=1
            for tag in output:
                output[tag].append(dict(status="incomplete"))
        elif not group:
            stats["fallback_no_members"]+=1
            for tag in output:
                output[tag].append(base)
        else:
            output["total"].append(dict(status="ok",text=str(len(group))))
            items=[next(votes) for _ in group]
            vals=[v.get("text","").strip(". *\n").upper() if v["status"]=="ok" else "" for v in items]
            stats.update(proposed=len(vals),approved=vals.count("YES"),rejected=vals.count("NO"))
            if set(vals)<={"YES","NO"}:
                output["reviewed"].append(dict(status="ok",text=str(vals.count("YES"))))
            else:
                stats["invalid_vote_cases"]+=1
                output["reviewed"].append(dict(status="incomplete"))
    assert next(votes,None) is None
    return output,stats


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["inventory","review"])
    (generate if p.parse_args().phase=="inventory" else predictions)(True)
