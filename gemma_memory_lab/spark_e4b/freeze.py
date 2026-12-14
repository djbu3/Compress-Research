"""Select new question IDs using only source metadata and text-overlap flags."""
import hashlib
import json
import unicodedata
from collections import defaultdict
from panels import HERE, LAB, catalog, digest
from jobs import get


def sessions(path):
    grouped = defaultdict(list)
    for item in get(path):
        if item["metadata"]["subtype"] == "turn_raw":
            grouped[item["metadata"]["session"]].append(item["memory"])
    return {digest(" ".join(unicodedata.normalize("NFKC", " ".join(turns)).casefold().split()))
            for turns in grouped.values()}


def main():
    dev = set(get(HERE/"dev_ids.json"))
    rows = list(catalog())
    seen = set()
    for r, f in rows:
        if digest(r["qid"]) in dev:
            seen.update(sessions(f))
    partition = get(LAB/"runs/access-20261214/split.json")["groups"]
    groups = defaultdict(list)
    for r, f in rows:
        h = digest(r["qid"])
        if h in dev:
            continue
        if r["benchmark"] == "locomo":
            if partition[r["group_id"]] != "holdout":
                continue
        groups[r["group_id"]].append((h, f))
    selected = []
    unique = set()
    skipped = 0
    for key in sorted(groups):
        take = 12 if key in partition else 60
        n = 0
        for h, f in sorted(groups[key], key=lambda pair:digest("transfer-v1/"+pair[0])):
            evidence = sessions(f)
            if evidence & seen:
                skipped += 1
                continue
            selected.append(h)
            unique.update(evidence)
            n += 1
            if n == take:
                break
        print(n, take, "new questions")
    assert not (seen & unique)
    print("sessions",len(seen),len(unique),"skipped due to overlap",skipped)
    assert len(selected)==120 and set(selected).isdisjoint(dev)
    with (HERE/"reserved_ids.json").open("x") as f:
        json.dump(selected, f, indent=2)
        f.write("\n")


if __name__=="__main__":
    main()
