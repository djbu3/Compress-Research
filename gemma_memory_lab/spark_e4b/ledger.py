"""Conservative speaker-local operations. Keep raw records alongside derived hints."""
import re
from collections import defaultdict
from datetime import date
from event_math import clock

STATUS=(
    ("unconfirmed", r"\b(might|may|think(?:ing)?|plan(?:ned|ning)?|considering|want|wish|hop(?:e|ing)|intend|would like|propos(?:ed|e))\b"),
    ("cancelled", r"\b(cancelled|canceled|called off|abandoned)\b"),
    ("negative",r"\b(not|never|didn't|did not|haven't)\b"),
    ("correction",r"\b(correction|mistaken|corrected|actually meant|i meant)\b"),
    ("disposed",r"\b(gave away|sold|donated|sent back|returned)\b"),
    ("acquired",r"\b(bought|received|picked up|adopted|obtained|purchased|acquired)\b"),
    ("completed",r"\b(completed|attended|achieved|finished|went on|visited)\b"),
    ("held",r"\b(own|possess|currently have)\b"),
)


def owner(rows,q):
    names={p for _,p,_ in rows if re.search(r"\b"+re.escape(p)+r"\b",q,re.I)}
    if len(names)!=1:
        return rows
    return [x for x in rows if x[1] in names]


def atomize(text):
    # Expand only a narrow coordination with a common head and an explicit verb.
    match=re.fullmatch(r"(I (?:own|finished|completed|bought|purchased|sold|visited) the )"
                       r"([\w-]+) and ([\w-]+) ([A-Za-z]+)s[.!]?",text,re.I)
    if match:
        return [match[1]+name+" "+match[4]+"." for name in (match[2],match[3])]
    return [text]


def ledger(rows, annotate=True):
    last=defaultdict(dict)
    out=[]
    for dt,p,text in rows:
        for sent in re.split(r"(?<=[.!?])\s+",text):
            for unit in atomize(sent):
                def refer(m):
                    head=m[1].casefold()
                    mention=last[p].get(head)
                    return m[0]+(" [possible reference: "+mention+"]" if mention else "")
                line=re.sub(r"\bthat ([a-zA-Z]+)\b",refer,unit)
                for match in re.finditer(r"\b(?:the|my|a|an) ([\w-]+) ([\w-]+)\b",unit,re.I):
                    last[p][match[2].casefold()]=match[1]+" "+match[2]
                if annotate:
                    status=next((s for s,r in STATUS if re.search(r,unit,re.I)),"statement")
                    hints=sorted(clock(date.fromisoformat(dt[:10]),unit))
                    if hints:
                        status+=", explicit date "+", ".join(map(str,hints))
                    line=f"({status}) "+line
                out.append(f"[{dt}] {p}: {line}")
    return "\n".join(out)


def natural(bank,indices,q):
    from gemma_memory_lab.dates import wall_time
    rows=[]
    for i in sorted(indices,key=lambda i:(wall_time(bank[i]["metadata"]["session_date"]),i)):
        it=bank[i]
        m=it["metadata"]
        when=wall_time(m["session_date"]).isoformat(" ","minutes")
        who="caption for "+m["source_owner"] if "source_owner" in m else m["speaker"]
        rows.append((when,who,it["memory"]))
    selected=owner(rows,q)
    if len(selected)<len(rows):
        # Retain other perspectives separately to resolve replies and ellipsis.
        additional=[r for r in rows if r[1]!=selected[0][1]]
        return ledger(selected)+"\nOther speakers and captions:\n"+ledger(additional)
    return ledger(rows)


def committed(rows):
    """Extract an affirmative completion set. Abstain on ambiguous anaphora.

    Resolve an elliptical completion only when one matching plan was the
    speaker's immediately preceding report. Keys never cross people.
    """
    plans=defaultdict(set)
    done=defaultdict(dict)
    for dt,p,text in rows:
        previous=plans.pop(p,set())
        for unit in atomize(text):
            work=re.fullmatch(r"I (planned to (?:complete|finish)|completed|finished) the ([\w-]+) ([\w-]+)[.!]?",unit,re.I)
            if work:
                verb,name,kind=work.groups()
                item=(name.casefold(),kind.casefold())
                if verb.lower().startswith("planned"):
                    plans[p].add(item)
                else:
                    done[p][item]=dt
                continue
            ref=re.fullmatch(r"I (?:finished|completed) that ([\w-]+)[.!]?",unit,re.I)
            if ref:
                matching=[pair for pair in previous if pair[1]==ref[1].casefold()]
                if len(matching)==1:
                    done[p][matching[0]]=dt
    return [f"{who} reported finishing {name} {kind} ({when})"
            for who,items in done.items() for (name,kind),when in items.items()]


def joined(rows,q):
    from event_math import table
    scoped=owner(rows,q)
    core=committed(scoped)
    if core:
        return (table(scoped)+"\nDerived completed activities, grouped by identity:\n"+
                "\n".join("- "+s for s in core))
    if any(clock(date.fromisoformat(dt),text) for dt,_,text in scoped):
        return table(scoped)
    return "\n".join(f"[{dt}] {p}: {text}" for dt,p,text in scoped)
