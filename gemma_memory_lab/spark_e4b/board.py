"""Revalidate the private paired runs. Only aggregates go into reports."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from evaluate import PROTOCOL, evaluate
from jobs import get, result, sha
from panels import HERE, catalog, digest
from gemma_memory_lab.metrics import paired_comparison
from gemma_memory_lab.diagnostics import labels, measure

MODELS = {
    "g": "google/gemma-4-E4B-it@4ecc2ba63bcac23ba4a767fc87025b1450f84c9c",
    "j": "nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80",
    "r": "Qwen/Qwen3-4B-Instruct-2507-FP8@8591804019c8b22094c3b5b4454e0edc05dffc98",
}
WORKERS = {"fd3f6e66d24d18d4dc77de40f367020025469750196e4f86912f085b3a93dd1b",
           "62eaa2308c31da5fbaeeaa2d9723981399ccee446bf11891708912f3a200da9c"}
PIVOTAL = "49c7de804652a14ac24ef3467f8c936161ebf2d567c55d235f4fda832b42f2c8"
READER = "d4d9aec9b10efb2cedc899200c1ee867c8bf8ddaa804ed0772889c189ce95b01"
PROTOCOL_READER = "1cc3f25d603ceb9c606e394270b886d1f78da42c8d7b9c45fbe5875d00d9f993"
JUDGE = "af1deae61a78f630ee4f54434783086d5660a349d849658abf79e1f09cd330f4"


def identity(role, tag):
    meta = get(f"{role}/{tag}.result")["identity"]
    assert meta["model"] == MODELS[role] and meta["version"] == "0.1.dev19754+g3a0914114"
    allowed=WORKERS|{PIVOTAL} if tag=="pivotal" else WORKERS
    assert meta["worker"] in {"j":{JUDGE}, "r":{READER, PROTOCOL_READER}, "g":allowed}[role]
    if role == "g":
        assert meta["template"] == get(HERE/"receipt.json")["hashes"]["chat_template.jinja"]
    return meta


def coverage(ts, panel, raw):
    # Offline stage attribution only, never called by the writer, reader or judge.
    src = {"locomo": raw/"locomo/locomo10.json",
           "longmemeval": raw/"longmemeval-s/longmemeval_s_cleaned.json"}
    marks = {k: labels(k, get(f), None) for k,f in src.items()}
    files = {r["qid"]: f for r,f in catalog()}
    def inspect(t, p):
        k = t["benchmark"]
        return measure(marks[k][t["qid"]], k, get(files[t["qid"]]), p["arms"])
    return [inspect(t,p) for t,p in zip(ts, panel, strict=True)]


def report(role, name, tags, raw=None):
    panel = get(name+".json")
    ts = get(name+"_targets.json")
    assert [digest(t["qid"]) for t in ts] == get(HERE/(name+"_ids.json"))
    assert PROTOCOL == "62b4a49a26dae5ae26a4230c513b82fb7f33a1c9d07627a18a621aae008bc7de"
    baseline = None
    out = {}
    src = coverage(ts, panel, raw) if raw else None
    for tag in tags:
        meta = identity(role,tag)
        jmeta = identity("j",role+"_"+tag)
        if baseline is None:
            fixed_j = jmeta
            fixed_r = meta["template"]
        assert jmeta == fixed_j and meta["template"] == fixed_r
        prompts = get(f"{role}/{tag}.job")["inputs"]
        for v, (_, user) in zip(panel, prompts, strict=True):
            assert v["question"] in user
        if "_brief_" in tag or "_ground_" in tag:
            identity("g",tag.replace("_brief_", "_distill_").replace("_ground_", "_distill_"))
        data = evaluate(role,tag,name,name+"_targets")
        if baseline is None:
            baseline = data
        summary = {}
        for suite, scores in data.items():
            rows = []
            stage = defaultdict(lambda:Counter())
            idx = [i for i,t in enumerate(ts) if t["benchmark"] == suite]
            for i,(s,st),(b,bst) in zip(idx,scores,baseline[suite],strict=True):
                t = ts[i]
                rows.append(dict(qid=t["qid"], group_id=t["group_id"], status=st, score=s,
                                 baseline_status=bst, baseline_score=b))
                if src:
                    item=src[i]
                    condition=item["status"]
                    if condition=="eligible":
                        condition="/".join(k if item["hits"][k]==item["required"] else "-"
                                           for k in ["raw","linked"])
                    state=stage[condition]
                    state.update(n=1, correct=int(s or 0), failed=int(st!="ok"),
                                 wins=int((s or 0)>(b or 0)), losses=int((s or 0)<(b or 0)))
            paired=paired_comparison(rows)
            row={"n":len(scores),"correct":int(sum(s or 0 for s,_ in scores)),
                 "status":dict(Counter(st for _,st in scores))}
            row.update({k:paired[k] for k in ("paired_n","source_groups","fixes","regressions",
                                            "ties","delta_pp","ci95_pp","complete")})
            if src:
                row["raw_linked_all_marked"]=dict(stage)
            summary[suite]=row
        out[tag]=summary
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["g","r"])
    p.add_argument("name")
    p.add_argument("tags",nargs="+")
    p.add_argument("--raw",type=Path,help="optional offline source audit")
    p.add_argument("--save",type=Path)
    args=p.parse_args()
    table=report(args.role,args.name,args.tags,args.raw)
    for tag, suites in table.items():
        print(tag,*(f"{k} {s['correct']}/{s['n']} +{s['fixes']}/-{s['regressions']} paired={s['paired_n']}"
                    for k,s in suites.items()))
    if args.save:
        args.save.write_text(json.dumps(table,indent=2)+"\n")
