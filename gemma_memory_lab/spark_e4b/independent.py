"""Uninspected external conversation benchmark. No reference or source label enters the reader."""
import ast
from collections import Counter
from pathlib import Path
import random
from jobs import submit,get,sha
from natural_ops import save
from panels import LAB,assemble,timeline,question
from gemma_memory_lab.writer import _source_items
from gemma_memory_lab.links import build_links
from intent import forms
from transport_audit import normalized
from latent_score import checksum

ROOT=Path("blind")
REVISION="3205395e897e7318c7b094ef4e6047b9b82dbb03"
PARQUET="c0519be25907005ba873c927c50877471d550873039d96c041554d0075a78ace"
SEED=301761
ARMS=("recall","apply")


def fingerprints(segments):
    keys=set()
    for s in segments:
        text=[x["text"] for x in s["turns"]]
        keys.add(normalized(" ".join(text)))
        keys.update(normalized(x+" "+y) for x,y in zip(text,text[1:]))
    return keys


def prior():
    keys=set()
    sample=set()
    questions=set()
    for k in ("beam","locomo","lme-asof"):
        d=LAB/"data"/k
        questions.update(normalized(v["question"]) for v in get(d/"questions.json"))
        for h in get(d/"sessions.json")["histories"]:
            keys.update(fingerprints(h["sessions"]))
            if k=="beam":
                sample.update(normalized(v["text"]) for s in h["sessions"] for v in s["turns"]
                              if len(v["text"].split())>=24)
    return keys,questions,sample


def sessions(chat):
    rows=[]
    for block in chat:
        times={r["time_anchor"] for r in block if r.get("time_anchor")}
        assert len(times)==1
        assert len(block)%2==0
        for i in range(0,len(block),2):
            pair=block[i:i+2]
            assert [v["role"] for v in pair]==["user","assistant"]
            turns=[dict(id=str(t["id"]),text=t["content"],speaker=t["role"],role=t["role"]) for t in pair]
            rows.append(dict(session_id="s"+str(len(rows)),date=next(iter(times)),turns=turns))
    return rows


def source():
    import duckdb
    path=ROOT/"100k.parquet"
    assert checksum(path)==PARQUET
    data=duckdb.execute("select conversation_id,conversation_seed.id,chat,probing_questions "
                        "from read_parquet(?)",[str(path)]).fetchall()
    assert len(data)==20
    data.sort(key=lambda v:sha(str(SEED)+v[0]))
    keys,questions,sample=prior()
    seen=set()
    asked=set()
    families=set()
    result=[]
    rejected=Counter()
    for cid,fam,chat,test in data:
        ss=sessions(chat)
        source=fingerprints(ss)
        texts={normalized(r["text"]) for s in ss for r in s["turns"]}
        probes=[v for cases in ast.literal_eval(test).values() for v in cases]
        qa={normalized(v["question"]) for v in probes}
        reason=next((name for name,flag in [
            ("old_source",bool(source&keys or texts&sample)),
            ("old_question",bool(qa&questions)),
            ("shared",bool(source&seen or qa&asked or fam in families))] if flag),None)
        if reason:
            rejected[reason]+=1
            continue
        if len(result)==8:
            continue
        assert len(probes)==20
        seen.update(source)
        asked.update(qa)
        families.add(fam)
        result.append((sha(str(SEED)+cid),ss,probes))
    assert len(result)==8,(len(result),dict(rejected))
    report=dict(dataset="Mohammadta/BEAM",revision=REVISION,file_sha256=PARQUET,
                split="100K",seed=SEED,groups=len(result),prior_fingerprints=len(keys),
                candidate_conflicts=dict(rejected),overlap=len(keys&seen),shared_questions=len(questions&asked),
                sources=len(seen),histories_sha=sha("".join(x[0] for x in result)))
    return result,report


def create():
    histories,receipt=source()
    rows,targets,requests=[],[],[]
    for group,ss,probes in histories:
        bank=build_links([it for s in ss for it in _source_items(group,s)])
        assert len(bank)==len(ss)*2
        for v in probes:
            i=len(rows)
            q=v["question"]
            view,_,_=assemble(q,None,bank)
            ids=view["arms"]["linked"]
            body=timeline(ids,bank)+"\n\n"+question(view)
            user=dict(question=q,date=None)
            prompts=forms(user,body)
            rows.append(user)
            assert v["rubric"] and all(isinstance(t,str) and t.strip() for t in v["rubric"])
            targets.append(dict(qid=sha(group+str(i)),group_id=group,rubric=v["rubric"]))
            requests.extend((i,k,prompts[k]) for k in ARMS)
    random.Random(SEED).shuffle(requests)
    receipt.update(n=len(rows),questions_sha=sha("".join(normalized(v["question"]) for v in rows)),
                   ordered_questions_sha=sha("".join(v["qid"] for v in targets)))
    save(ROOT/"rows.json",rows)
    save(ROOT/"targets.json",targets)
    save(ROOT/"order.json",[[i,k] for i,k,p in requests])
    save(ROOT/"sources.json",receipt)
    submit("g","external",[p for i,k,p in requests])
    print(receipt)


if __name__=="__main__":
    create()
