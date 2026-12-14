"""Source-anchored natural inventory. Per-record contributions are shared across selectors."""
from collections import Counter
import argparse
import json
import re
from board import identity
from jobs import get,result,submit

SELECT="""The records are numbered. Identify every record that may bear on the final count. Include repeated observations, corrections, other participants, prior or future plans if relevant. Include every possible contributor even if its final status is uncertain. Reply with only the comma-separated integer record IDs. If none return NONE."""
SHARE="""Use only the records to answer a count question. Determine the contribution attributable to the specified record, in the requested units. A single record can report many units. Use the entire conversation to check identities, time and updates. Assign a repeated event only to its earliest supporting record. When a later explicit correction or inclusive total replaces an earlier count for the same group, count only the latest valid total and zero for superseded amounts. Allow unrelated objects to coexist. If this record makes no supported contribution, give zero. Return ONLY the nonnegative integer."""
WORDS=re.compile(r"[a-z]{3,}")
STOP=set("how many different when have did from there that this over since are with does what had the and their after get last past months month days years for during was recently you now which all these what any used number not for has just only out been".split())


def terms(s):
    return {w.removesuffix("s") for w in WORDS.findall(s.lower()) if w not in STOP}


def split(text):
    # Keep every character of the original timeline. IDs track reports, not factual labels.
    history,q=text.rsplit("\n\nQuestion: ",1)
    records=re.split(r"(?m)(?=^(?:user|assistant): )",history)
    assert "".join(records)==history
    intro=records.pop(0)
    if not records:
        raise ValueError("empty view")
    marked=intro+"".join(f"[{i}] "+v for i,v in enumerate(records,1))
    return marked+"\n\nQuestion: "+q,records


def material():
    identity("g","counts_original")
    prompts=get("g/counts_original.job")["inputs"]
    questions=get("counts.json")
    # First 19 are the LoCoMo questions. LongMemEval has user/assistant turns.
    for i in range(19,len(prompts)):
        text,records=split(prompts[i][1])
        q=questions[i]["question"]
        yield text,records,q


def prepare():
    select=[]
    repeat=[]
    parts=[]
    for text,records,q in material():
        select.append([SELECT,text])
        repeat.append([get("g/counts_original.job")["inputs"][len(select)+18][0],text])
        parts.extend([SHARE,text+f"\n\nReturn just the contribution from record [{i}]."] for i in range(1,len(records)+1))
    submit("g","witness_pick",select)
    submit("g","witness_direct",repeat)
    submit("g","witness_units",parts)


def parse(r):
    if r["status"]!="ok":
        return None
    s=r["text"].strip(" .\n*")
    if s.upper()=="NONE":
        return set()
    s=s.replace("[","").replace("]","")
    return {int(x) for x in re.split(r"[ ,\n]+",s)} if re.fullmatch(r"\d+(?:[ ,\n]+\d+)*",s) else None


def compute(accept_zero=False):
    for tag in ("witness_pick","witness_direct","witness_units"):
        identity("g",tag)
    decisions=iter(result("g","witness_units"))
    picks=result("g","witness_pick")
    direct=result("g","witness_direct")
    common={"numbered":direct,"model":[],"all":[],"lexical":[]}
    stats=Counter()
    traces=[]
    for (text,rec,q),p in zip(material(),picks,strict=True):
        votes=[next(decisions) for _ in rec]
        vals=[r.get("text","").strip(" .\n*") for r in votes]
        if accept_zero:
            vals=["0" if s=="zero" else s for s in vals]
        values={k:int(s) if r["status"]=="ok" and re.fullmatch(r"\d{1,9}",s) else None
                for k,(r,s) in enumerate(zip(votes,vals,strict=True),1)}
        all_keys=set(values)
        picked=parse(p)
        if picked is not None and not picked<=all_keys:
            picked=None
        lexical={k for k,r in enumerate(rec,1) if terms(q)&terms(r)}
        stats.update(slots=len(all_keys),lexical=len(lexical),model=len(picked or ()),
                     invalid_selector=int(picked is None),invalid_votes=sum(v is None for v in values.values()))
        for name,indices in [("model",picked),("all",all_keys),("lexical",lexical)]:
            valid=indices is not None and all(values[k] is not None for k in indices)
            y={"status":"ok","text":str(sum(values[k] for k in indices))} if valid else {"status":"incomplete"}
            common[name].append(y)
        traces.append((values,picked,lexical))
    assert next(decisions,None) is None
    return common,stats,traces


if __name__=="__main__":
    prepare()
