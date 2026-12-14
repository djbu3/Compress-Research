"""Write dialogue links without treating proximity as a semantic relation."""
from collections import defaultdict

from .semantics import annotate_item


def build_links(bank):
    """Retain originals. Attach caption siblings and one reply on either side.

    All links refer to original occurrences in *one* history. Neither recurrence
    nor a matching speaker is an instruction to merge events or overwrite facts.
    """
    by_position = defaultdict(list)
    sources = {}
    for item in bank:
        md = item["metadata"]
        if md.get("subtype") in {"turn_raw", "caption_raw"}:
            pos = (md["session"], md["turn_idx"])
            if item["id"] in sources:
                raise ValueError("Source IDs must be unique")
            sources[item["id"]] = pos
            by_position[pos].append(item["id"])
    result = []
    for item in bank:
        if item["id"] in sources:
            session, i = sources[item["id"]]
            item = annotate_item(item)
            item["metadata"]["dialogue_links"] = [
                ref for j in (i, i - 1, i + 1) for ref in by_position.get((session, j), ())
                if ref != item["id"]]
        result.append(item)
    return result


def expand_links(bank, indices):
    """One hop from each seed or its explicit source. No transitive flood."""
    by_id = {item["id"]: i for i, item in enumerate(bank)}
    if len(by_id) != len(bank):
        raise ValueError("Ambiguous evidence IDs")
    seeds = list(dict.fromkeys(indices))
    result = dict.fromkeys(seeds)
    for i in seeds:
        md = bank[i]["metadata"]
        for ref in md.get("source_item_ids", []):
            if ref in by_id:
                result[by_id[ref]] = None
    for i in list(result):
        md = bank[i]["metadata"]
        for ref in md.get("dialogue_links", []):
            if ref not in by_id:
                raise ValueError("Dangling dialogue link")
            linked = bank[by_id[ref]]["metadata"]
            if (md.get("subtype") not in {"turn_raw", "caption_raw"}
                    or linked.get("subtype") not in {"turn_raw", "caption_raw"}
                    or md["session"] != linked["session"]
                    or abs(md["turn_idx"] - linked["turn_idx"]) > 1):
                raise ValueError("Invalid dialogue link")
            result[by_id[ref]] = None
    return list(result)
