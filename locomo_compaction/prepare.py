"""Pin the release and separate constructor and evaluation views. Run from project root."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

UPSTREAM = "https://github.com/snap-research/locomo"
REVISION = "3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376"
# The three Git blob IDs came from GitHub fetch_file at REVISION.
PINS = {
    "data/locomo10.json": ("sources/locomo/locomo10.json", "d95b872480b413d935821fdc3c84f8a8f5f29e73",
                           "79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4"),
    "task_eval/evaluation.py": ("tools/locomo-evaluation.py", "8f597dd687e66832da1f6f04a169e05622049576",
                                "8e3be5d57ff2ff9ec5cd05939592f468c5f3f1fd95d13e431932bdf6bf0fd6fd"),
    "LICENSE.txt": ("tools/locomo-license", "fe463e0f7888bbf8b82e42d55f5743508ddafb7e",
                    "41003d4a74749c0220e33dd415042164b5a1093ed401f36277234f772d22d3d0")
}
TOKENIZER_SHA = "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4"
CATEGORIES = {1:"multi-hop", 2:"temporal", 3:"open-domain", 4:"single-hop", 5:"adversarial"}
EXPECTED = {1:282, 2:321, 3:96, 4:841, 5:446}
DEV = ["conv-41", "conv-26", "conv-30"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def freeze(path, payload):
    """Idempotent. A changed artifact requires a clean experiment directory."""
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    if not isinstance(payload, bytes):
        payload = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode()
    if path.exists():
        if path.read_bytes() != payload:
            raise RuntimeError(f"Refusing to overwrite changed artifact {path}")
    else:
        path.write_bytes(payload)
    return sha(payload)


def constructor_view(c):
    ids = sorted(int(m[1]) for k in c if (m := re.fullmatch(r"session_(\d+)", k)))
    if ids != list(range(1, len(ids)+1)):
        raise ValueError(f"Missing sessions within {ids}")
    sessions = []
    for i in ids:
        turns = []
        for j, t in enumerate(c[f"session_{i}"], 1):
            record = {k: t[k] for k in ("speaker", "text", "dia_id")}
            if not all(isinstance(v, str) and v.strip() for v in record.values()):
                raise ValueError((i,j,"missing required value"))
            if record["dia_id"] != f"D{i}:{j}":
                raise ValueError((i,j,"unexpected dialogue ID"))
            turns.append(record)
        if not turns:
            raise ValueError(f"Empty session {i}")
        sessions.append({"session":i, "date":c[f"session_{i}_date_time"], "turns":turns})
    return sessions


def inspect(x, ntok):
    conv, c, qas = x["sample_id"], x["conversation"], x["qa"]
    history = constructor_view(c)
    dates = sorted(int(m[1]) for k in c if (m := re.fullmatch(r"session_(\d+)_date_time", k)))
    timestamps = [datetime.strptime(c[f"session_{i}_date_time"], "%I:%M %p on %d %B, %Y") for i in dates]
    meta = {"sample_id":conv, "sessions":[], "qa":len(qas),
            "qa_by_category":dict(sorted(Counter(q["category"] for q in qas).items())),
            "required_turn_fields_missing":0, "orphan_timestamps":sorted(set(dates)-{s["session"] for s in history}),
            "timestamp_inversions":[[i,j] for i,j,a,b in zip(dates, dates[1:], timestamps, timestamps[1:]) if a>b],
            "adversarial_missing_answer":0, "numeric_answers":0, "empty_evidence":[], "unresolved_evidence":{}}
    source_ids = set()
    for s in history:
        source_ids.update(t["dia_id"] for t in s["turns"])
        meta["sessions"].append(dict(session=s["session"], date=s["date"], turns=len(s["turns"]),
            dropped_captions=sum("blip_caption" in t for t in c[f"session_{s['session']}"]),
            raw_text_tokens=ntok("\n".join(t["text"] for t in s["turns"])),
            json_tokens=ntok(json.dumps(s, ensure_ascii=False, separators=(",",":")))))
    for i,q in enumerate(qas):
        if not q["question"].strip() or q["category"] not in CATEGORIES or not isinstance(q["evidence"],list):
            raise ValueError((conv,i,"bad QA"))
        if "answer" not in q:
            if q["category"] != 5:
                raise ValueError((conv,i,"missing answer"))
            meta["adversarial_missing_answer"] += 1
        if type(q.get("answer")) is int:
            meta["numeric_answers"] += 1
        if not q["evidence"]:
            meta["empty_evidence"].append(i)
        elif bad := sorted(set(q["evidence"])-source_ids):
            meta["unresolved_evidence"][i] = bad
    meta["inputs_sha256"] = freeze(f"inputs/{conv}.json", history)
    meta["offline_sha256"] = freeze(f"offline/{conv}.json", qas)
    return meta


def prepare(root, official_tree):
    import tokenizers
    pins = {}
    for name,(local,blob_id,digest) in PINS.items():
        payload = (root / (name if official_tree else local)).read_bytes()
        oid = hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()
        if (oid, sha(payload)) != (blob_id,digest):
            raise ValueError(f"Release mismatch {name}")
        pins[name] = {"git_blob_sha1":oid, "sha256":digest}
        if name == "data/locomo10.json":
            rows = json.loads(payload)
        else:
            freeze("offline/upstream/"+name, payload)
    if sha(Path("tokenizer.json").read_bytes()) != TOKENIZER_SHA:
        raise ValueError("Tokenizer mismatch")
    tok = tokenizers.Tokenizer.from_file("tokenizer.json")
    samples = [inspect(x, lambda s:len(tok.encode(s, add_special_tokens=False).ids)) for x in rows]
    ids = [s["sample_id"] for s in samples]
    qa_counts = Counter(q["category"] for x in rows for q in x["qa"])
    if (len(set(ids)), len(ids), qa_counts) != (10,10,EXPECTED) or not set(DEV).issubset(ids):
        raise ValueError("Unexpected release counts")
    smk = "smk/research/semantic-memory-knapsack/"
    exposure = {
        "prior_exposure":ids, "status":"retrospective",
        "sources":[
            {"path":"handoff.md","finding":"Section 9.4 assigns conv-41 to development."},
            {"path":"MEMORY_RESEARCH/docs/PHASE1_REPORT.md:20", "finding":"Retrieval study on all five older development conversations.",
             "development":["conv-30","conv-41","conv-42","conv-43","conv-47"],
             "id_source":"MEMORY_RESEARCH and MEMORY_RESEARCH_PHASE2 .local/development/locomo.jsonl",
             "development_sha256":"e1427d429f6493106f571d818dcc4f2af584acfbc11a44d9d3e525b2f0c12330"},
            {"path":smk+"locomo-strong-agent-poc/conditioned-ingestion/PROTOCOL.md:3",
             "finding":"Earlier LoCoMo writer development used conv-26, conv-30 and conv-41.",
             "file_sha256":"b81c0ad6b9892067d92d5595e32d7303e27e02ec4f524d9499358602b56463d9"},
            {"path":smk+"dependency-retrieval/REGISTRATION.md:7",
             "finding":"All ten histories had prior writer studies and endpoint QA.",
             "file_sha256":"d1173326c8867cccce7f8aa6d7e4090c76f638ec96acc38ae20d61b840d44390"}
        ]}
    split = {"dev":DEV, "eval":[i for i in ids if i not in DEV], "retrospective":True,
             "rule":"Reuse prior writer development panel with conv-41 first. Compare on seven remaining histories. All were previously exposed."}
    all_sessions = [a for s in samples for a in s["sessions"]]
    totals = {"sessions":len(all_sessions), "turns":sum(s["turns"] for s in all_sessions),
              "raw_text_tokens":sum(s["raw_text_tokens"] for s in all_sessions),
              "json_tokens":sum(s["json_tokens"] for s in all_sessions),
              "captions_excluded":sum(s["dropped_captions"] for s in all_sessions),
              "qa_count":sum(qa_counts.values()), "qa_by_category":dict(sorted(qa_counts.items()))}
    manifest = {"repository":UPSTREAM,"commit":REVISION,"files":pins,
                "attribution":"Maharana et al., Evaluating Very Long-Term Conversational Memory of LLM Agents, ACL 2024",
                "license":"CC BY-NC 4.0 (see offline/upstream/LICENSE.txt)",
                "modifications":"Text only. No images, captions, image queries or derived annotations. QA isolated in offline/. No QA removed.",
                "order":"Numeric session keys with dialogue only. Ignore and report orphan timestamps.",
                "qa_index":"Zero-based within conversation. Evidence anomalies affect support analysis only.",
                "categories":CATEGORIES, "tokenizer":"tokenizer.json", "tokenizer_sha256":TOKENIZER_SHA,
                "tokenizers_version":tokenizers.__version__,
                "counts":"No special tokens. raw_text_tokens joins text by LF per session. json_tokens uses compact UTF-8 constructor session object.",
                "split_sha256":freeze("split_manifest.json",split), "exposure_sha256":freeze("exposure_manifest.json",exposure),
                "totals":totals,"conversations":samples}
    print("data_manifest.json",freeze("data_manifest.json",manifest))
    print(totals)
    print(split)
    for stage in ("dev","eval"):
        cohort = [s for s in samples if s["sample_id"] in split[stage]]
        print(stage, sum(len(s["sessions"]) for s in cohort), "sessions", sum(s["qa"] for s in cohort), "QA",
              sum((Counter(s["qa_by_category"]) for s in cohort),Counter()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("../MEMORY_RESEARCH/.local"))
    parser.add_argument("--official-tree", action="store_true", help="Use checked-out snap-research/locomo tree as --source.")
    args = parser.parse_args()
    prepare(args.source, args.official_tree)
