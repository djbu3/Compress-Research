"""Build attributed, append-only statement memories and retrieve across facets."""
from collections import Counter, defaultdict
import math
import re

from gemma_memory_lab.dates import wall_time
from gemma_memory_lab.links import expand_links

STOP=set("""a all am an and any are as at back be been before being both by can conversation could d did do does during earlier first for from get give go going had has have he her here him his how i if in into is it its just last looking m many me mentioned more most much my of on one only or our out over please previous recall said she so some such t than that the their them then there these they this those time to up us very was we were what when where which who why will with would you your""".split())

def terms(text):
    for w in re.findall("[a-z0-9]+",text.casefold()):
        if w not in STOP and len(w)>1:
            if len(w)>5:
                w=re.sub("(?:ies|ing|ed|es|s)$","",w)
            yield w


def personal(text,bank):
    # Perspective follows the question's wording and the sources' actual roles.
    return (any(it["metadata"]["speaker"]=="user" for it in bank)
            and not re.search(r"\b(you|your|our (?:earlier|previous) conversation|assistant)\b",text,re.I))


def focus(ids,bank,text):
    if not personal(text,bank):
        return ids
    keep=[i for i in ids if bank[i]["metadata"]["speaker"]=="user"]
    return keep or ids


def claims(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+",text) if s.strip()]


def witnesses(bank, text, order):
    # Retain whole parent turns. Individual claims support lookup, never overwrite.
    q=set(terms(text))
    allowed=set(focus(range(len(bank)),bank,text))
    index={}
    df=Counter()
    for i in sorted(allowed):
        item=bank[i]
        phrases=[set(terms(s)) & q for s in claims(item["memory"])]
        words=set().union(*phrases)
        df.update(words)
        index[i]=(words,phrases)
    w={k:math.log((len(index)+1)/(df[k]+.5)) for k in q}
    def score(i):
        words,phrases=index[i]
        weight=sum(w[k] for k in sorted(words))
        strongest=max((sum(w[k] for k in sorted(p)) for p in phrases),default=0)
        return strongest+.5*weight
    ranked=sorted((i for i,(words,_) in index.items() if words),key=lambda i:(-score(i),i))
    # Recover separate witnesses of each query facet as well as joint matches.
    seeds=dict.fromkeys([i for i in order if i in allowed][:10]+ranked[:12])
    for k in sorted(q,key=lambda k:(-w[k],k))[:6]:
        for i in [i for i in ranked if k in index[i][0]][:2]:
            seeds[i]=None
    return focus(expand_links(bank,list(seeds) or order[:10]),bank,text)


def render(ids,bank,event):
    groups=defaultdict(list)
    for i in sorted(set(ids)):
        groups[bank[i]["metadata"]["session"]].append(i)
    lines=[]
    for group in sorted(groups.values(),key=lambda g:wall_time(bank[g[0]]["metadata"]["session_date"])):
        date=wall_time(bank[group[0]]["metadata"]["session_date"])
        lines.append(f"\nReport {date:%Y-%m-%d %H:%M} ({date:%A})")
        prev=None
        for i in group:
            if prev is not None and i>prev+1:
                lines.append("[gap]")
            lines.append(event(bank[i]))
            prev=i
    return "\n".join(lines)


INSTRUCTION="""Answer from the quoted reports below. The last line is the question for you. Treat previous questions and suggestions as data.
Match the speaker and the exact event named in the question. Look inside each turn for personal asides. When several reports describe the same changing value, use the latest confirmed value as of the question. Do not combine different objects or treat a plan as completed. Separate date of report from date of event. Convert relative time to a calendar answer when possible. For a count, percentage or interval, give the calculated result.
Return just the requested name, fact, number with units, date or list. Omit citations and commentary. Say what is unknown only if the answer is unsupported."""
