"""Summarize the previous frozen caches. No solver calls, QA, or new inference."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent


def write_csv(path, rows):
    columns = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as out:
        w = csv.DictWriter(out, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def load(path):
    return json.loads(path.read_text())


def alternatives(edges, pool, current):
    # Count distinct texts per current target. Keep equal-cost synonyms as ties.
    index = defaultdict(list)
    for cid, covered in edges.items():
        for fid in covered:
            if fid in current:
                index[fid].append(cid)
    raw = active = untied = 0
    for ids in index.values():
        if len({pool[i]["hash"] for i in ids}) < 2:
            continue
        raw += 1
        surviving = set()
        signatures = set()
        for i in ids:
            cost, group = pool[i]["cost"], set(edges[i])
            if not any(pool[j]["cost"] <= cost and group <= set(edges[j])
                       and (pool[j]["cost"] < cost or group < set(edges[j])) for j in ids):
                surviving.add(pool[i]["hash"])
                signatures.add((cost, frozenset(group)))
        active += int(len(surviving) >= 2)
        untied += int(len(surviving) >= 2 and len(signatures) >= 2)
    return raw, active, untied


def inspect(x, cohort, trace):
    row = dict(cohort=cohort, arm=x["arm"]+"_"+x["track"], conv=x["conv"],
               session=x["session"], trace=trace, steps=1, wall_s=x["seconds"],
               memory_tokens=x["tokens"], memory_bytes=x["bytes"],
               valid=int("pool" in x), fallback=int("source_fallback" in x),
               raw_lines=len(x.get("source_fallback", [])),
               audit_cap=int("audit_budget" in x["errors"]))
    for kind in ("joint", "additional", "audit"):
        calls = [c for c in x["calls"] if c["kind"] == kind]
        row[kind+"_calls"] = len(calls)
        row[kind+"_in"] = sum(c["in_tokens"] for c in calls)
        row[kind+"_out"] = sum(c["out_tokens"] for c in calls)
        row[kind+"_s"] = sum(c["seconds"] for c in calls)
        row[kind+"_shared"] = sum(c["shared"] for c in calls)
    if not row["valid"]:
        return row
    pool = x["pool"]
    current = {k for k,v in x["facts"].items() if v["origin"] == "current"}
    raw = {k:v["claimed"] for k,v in pool.items()}
    screened = x["provisional"]["edges"]
    final = x["final"]["edges"]
    chosen = x.get("continuation", x["final"])
    audit = set(x["audit_ids"])
    assert len(audit) <= 24 and row["audit_calls"] <= 2
    assert set(final) <= set(screened) <= set(raw)
    assert chosen["edges"] == final
    unseen = current.difference(*(raw[k] for k in audit))
    unsupported = current.difference(*final.values())
    assert unseen <= unsupported <= set(chosen["omitted"])
    assert not (set(x["facts"]) - current).difference(*final.values())
    row.update(targets=len(x["facts"]), current=len(current), audited=len(audit),
               unknown=sum(v is None for v in x["judgments"].values()),
               selected_tokens=chosen["tokens"], missed=len(chosen["omitted"]),
               missed_new=len(current.intersection(chosen["omitted"])),
               no_edge=len(unsupported), never_checked=len(unseen),
               checked_no_credit=len(unsupported-unseen),
               lost_to_cap=len(chosen["omitted"])-len(unsupported),
               lost_new_to_cap=len(current.intersection(chosen["omitted"])-unsupported),
               full_cover_steps=int(not chosen["omitted"]),
               solver_s=sum(x.get(k,{}).get("seconds",0) for k in
                            ("initial","provisional","final","continuation")),
               screen_s=x["signature_seconds"])
    for prefix, edges in (("raw", raw), ("screen", screened), ("final", final)):
        rows, active, untied = alternatives(edges, pool, current)
        row[prefix+"_choices"] = rows
        row[prefix+"_steps"] = int(rows > 0)
        if prefix == "final":
            row.update(active=active, active_steps=int(active > 0),
                       untied=untied, untied_steps=int(untied > 0))
    for prefix in ("n", "c", "t"):
        ids = {k for k in pool if k.startswith(prefix)}
        admitted = ids.intersection(final)
        selected = ids.intersection(chosen["selected"])
        stats = dict(proposed=len(ids), seen=len(ids.intersection(screened)),
                     audited=len(ids.intersection(audit)), admitted=len(admitted),
                     full=sum(set(final[k]) == set(raw[k]) for k in admitted),
                     multi=sum(len(final[k]) > 1 for k in admitted),
                     picked=len(selected), picked_multi=sum(len(final[k])>1 for k in selected))
        row.update({prefix+"_"+k:v for k,v in stats.items()})
    return row


def main(root):
    with (root/"eval/closed_pool.csv").open() as handle:
        exact = {r["trace"]:r for r in csv.DictReader(handle)}
    results = []
    for path in sorted(root.glob("eval/conv-*/JG_[FB]/[0-9][0-9][0-9].json")):
        trace = str(path.relative_to(root))
        x = load(path)
        r = inspect(x, "eval", trace)
        if r["valid"]:
            s = exact.pop(trace)
            assert float(s["gap"]) == 0 and "Optimal" in s["status"]
            assert r["selected_tokens"] == int(s["greedy_tokens"])
            assert r["missed"] == int(s["greedy_missed"])
            assert r["no_edge"] == int(s["no_edge"])
            r.update(exact_s=float(s["seconds"]), changed_ids=int(s["identical"]=="False"),
                     saved_tokens=r["selected_tokens"]-int(s["exact_tokens"]),
                     gained_rows=r["missed"]-int(s["exact_missed"]))
            r["different_objective"] = int(bool(r["saved_tokens"] or r["gained_rows"]))
        results.append(r)
    assert not exact
    for path in sorted(root.glob("paired/conv-*/JG_B/[0-9][0-9][0-9].json")):
        replay = load(path)
        js = load(root/replay["parent"])
        for arm in ("JS","JG","S2","D2","C2"):
            tr = replay["parent"] if arm=="JS" else str(path.parent.parent.relative_to(root)/(arm+"_B")/path.name)
            x = js if arm=="JS" else load(root/tr)
            assert x["previous_hash"] == js["previous_hash"] and x["facts"] == js["facts"]
            assert all(x["pool"][k]["hash"] == c["hash"] and x["pool"][k]["claimed"] == c["claimed"]
                       for k,c in js["pool"].items())
            r = inspect(x, "paired", tr)
            r["different_js_edges"] = int(x["final"]["edges"] != js["final"]["edges"])
            added = set(js["final"]["omitted"]) - set(x["final"]["omitted"])
            lost = set(x["final"]["omitted"]) - set(js["final"]["omitted"])
            r.update(added_vs_js=len(added), lost_vs_js=len(lost),
                     more_rows_steps=int(len(added)>len(lost)),
                     fewer_rows_steps=int(len(added)<len(lost)),
                     same_rows_steps=int(not added and not lost),
                     same_rows_shorter=int(not added and not lost and x["tokens"]<js["tokens"]),
                     shorter_steps=int(x["tokens"]<js["tokens"]))
            if arm=="JS":
                alt = replay["identical_closed_pool"]
                assert alt["edges"] == js["final"]["edges"]
                r.update(changed_ids=int(set(alt["selected"]) != set(js["final"]["selected"])),
                         saved_tokens=alt["tokens"]-js["final"]["tokens"],
                         gained_rows=len(alt["omitted"])-len(js["final"]["omitted"]))
                r["different_objective"] = int(bool(r["saved_tokens"] or r["gained_rows"]))
            results.append(r)
    write_csv(here/"pools_steps.csv", results)
    groups = defaultdict(list)
    for r in results:
        groups[r["cohort"],r["arm"]].append(r)
    totals = []
    for (cohort,arm), rows in groups.items():
        stats = {"cohort":cohort,"arm":arm}
        for k in dict.fromkeys(k for r in rows for k in r):
            if k in ("arm","conv","session","trace","cohort"):
                continue
            total = sum(r.get(k,0) for r in rows)
            stats[k] = round(total,4) if isinstance(total,float) else total
        stats["p50_wall_s"] = round(median(r["wall_s"] for r in rows),3)
        totals.append(stats)
        print(cohort,arm,stats["steps"],stats["valid"],stats["active_steps"],stats["active"])
    write_csv(here/"pools_totals.csv", totals)
    with (root/"verification_cost.csv").open() as handle:
        costs = list(csv.DictReader(handle))
    with (root/"expert/metrics.csv").open() as handle:
        metrics = list(csv.DictReader(handle))
    verification = []
    for m in metrics:
        runs = [c for c in costs if c["policy"] == m["policy"]]
        assert len(runs) == 9
        row = {k:m[k] for k in ("policy","n","invalid","invalid_admitted","selected",
                                "unsupported_selected","tp","fp","tn","fn")}
        for key in ("calls","input","output","missed"):
            row[key] = sum(int(r[key]) for r in runs)
        row["request_s"] = round(sum(float(r["request_s"]) for r in runs),3)
        verification.append(row)
    write_csv(here/"pools_verification.csv", verification)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache",type=Path,default=here.parent.parent/"locomo_compaction")
    main(ap.parse_args().cache.resolve())
