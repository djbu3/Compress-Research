"""Manual decisions on conv-41 text and QA only. This module never accesses generated traces."""
from collections import Counter
import json
from pathlib import Path
from prepare import freeze,sha

INCLUDE = {
    1:"D2:1 says yesterday relative to 22 December 2022. No second car donation identified.",
    3:"D3:5 describes John's group serving at a homeless shelter. D2:1 identifies Maria's volunteering there. Later activities leave this shared type intact.",
    4:"D3:1 explicitly dates the online group joining to last week. D27:1 describes inviting others to a virtual group, with no new joining date. No identity between those groups assumed.",
    65:"D1:8 specifies John's two main issues. Later references including D9:8 and D12:5 reaffirm them.",
    66:"D1:10 describes John's childhood motivation. D9:10 concerns later understanding, not his original experience.",
    67:"D1:10–12 identify the funded school and the stated effect in text. The photo is unnecessary.",
    70:"D2:20–24 identify the photographed family dinner and pizza in text. The photo is unnecessary.",
    71:"D3:1 explicitly describes joining a service-focused group. D27:1 describes inviting others to a group, not another joining event.",
    72:"D3:5 gives the completed group service activities. D3:7 is brainstorming. Later volunteering is not attributed to this same group."
}
EXCLUDE = {
    2:"D1:4 confirms kickboxing but D2:28 only says John is off to do taekwondo. Completion of the second martial art is uncertain.",
    5:"D3:15 is John's childhood recollection. Maria's visit is in D3:14. The cited turn is wrong and D19:22–23 also references a vacation in a beach discussion.",
    68:"Question presupposes December 2023, while D1:3 is dated December 2022.",
    69:"Question presupposes December 2023, while D2:1 reports the previous day in December 2022."
}


def panel():
    data = Path("inputs/conv-41.json").read_bytes()
    labels = Path("offline/conv-41.json").read_bytes()
    meta = next(r for r in json.loads(Path("data_manifest.json").read_text())["conversations"] if r["sample_id"]=="conv-41")
    if sha(data)!=meta["inputs_sha256"] or sha(labels)!=meta["offline_sha256"]:
        raise ValueError("Dataset mismatch")
    ids = {t["dia_id"] for s in json.loads(data)[:3] for t in s["turns"]}
    rows = []
    for i,q in enumerate(json.loads(labels)):
        if q["category"]==5:
            rule,why="adversarial","Category 5 reserved for terminal QA."
        elif not q["evidence"]:
            rule,why="missing_evidence","No annotated support."
        elif not set(q["evidence"]).issubset(ids):
            rule,why="later_evidence","At least one annotated turn is outside the first three sessions."
        elif i in INCLUDE:
            rule,why="include",INCLUDE[i]
        else:
            rule,why="ambiguous",EXCLUDE[i]
        rows.append(dict(qid=i,category=q["category"],evidence=q["evidence"],rule=rule,reason=why))
    assert {r["qid"] for r in rows if r["rule"]=="include"} == set(INCLUDE)
    assert {r["qid"] for r in rows if r["rule"]=="ambiguous"} == set(EXCLUDE)
    return dict(conv="conv-41",session=3,source_sha256=sha(data),qa_sha256=sha(labels),eligible_qids=sorted(INCLUDE),
                policy="Secondary prefix only. Use all non-adversarial questions with complete annotated prefix evidence and an unambiguous supported answer independent of later events. Review of raw source and QA only, zero-based indices. No method outputs informed eligibility.",
                counts=dict(Counter(r["rule"] for r in rows)),decisions=rows)


if __name__=="__main__":
    p=panel()
    print(p["counts"],p["eligible_qids"],freeze("offline/conv-41-s03-eligibility.json",p))
