"""Read-only regression checks. Run in the project root with ./run tests/test_core.py."""
import collections
import gzip
import json
import resource
import unittest
from pathlib import Path
from unittest.mock import patch

soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
if soft == resource.RLIM_INFINITY or soft > 40:
    resource.setrlimit(resource.RLIMIT_CPU, (40, hard))

import numpy as np

import common
import compare
import judge
import memory
import policies
import spans
import store


def independent_score(paths, atoms, ids):
    """Direct subset test, independent of the rank-threshold implementation."""
    ids = set(ids)
    entailed, contradicted = set(), set()
    for atom, (supports, clashes) in atoms.items():
        if any(ids.issuperset(g) for g in supports):
            entailed.add(atom)
        if any(ids.issuperset(g) for g in clashes):
            contradicted.add(atom)
    routes = [set(p) for p in paths]
    usable = entailed - contradicted
    partial = max(len(r & usable) / len(r) for r in routes)
    if any(r <= usable for r in routes):
        return "E", partial
    return ("C" if any(r & contradicted for r in routes) else "M"), partial


def prefixes(costs, ranked, limit):
    ranked = list(ranked)[:limit]
    out = [ranked[:k] for k in common.K]
    for budget in common.B:
        picked = []
        for i in ranked:
            if costs[i] > budget:
                break
            picked.append(i)
            budget -= costs[i]
        out.append(picked)
    return out


class Support(unittest.TestCase):
    def test_witness_subsequences(self):
        parent = {"records": ["a", "gap", "b", "c", "d", "R", "R"]}
        # Source witnesses are one-based. Removing a row cannot bridge a missing premise.
        evidence = {"4": [[[1, 3], [2]], [[4, 5]]], "6": [[[6, 7]], []]}
        state = dict(h="fake", arm="atom_cap", base="atom", records=["a", "b", "d", "R"])
        with patch.object(judge, "read", side_effect=lambda p: parent if str(p).startswith("snap") else evidence):
            self.assertEqual(judge.witnesses(state), {4: ([(0, 1)], []), 6: ([], [])})
            state["records"] = ["a", "gap", "c", "d", "R", "R"]
            self.assertEqual(judge.witnesses(state), {4: ([(1,)], [(2, 3)]), 6: ([(4, 5)], [])})
            state["records"] = ["imaginary"]
            with self.assertRaises(AssertionError):
                judge.witnesses(state)

    def test_archive_digest(self):
        state = dict(h="x", arm="B", source_key="k", sha="hash", records=["1", "2"])
        row = dict(digest="hash", evidence={"5": [[[2]], [[1]]]})
        with patch.object(judge, "original", return_value={"k": row}), patch.object(judge, "read", return_value=[]):
            self.assertEqual(judge.witnesses(state)[5], ([(1,)], [(0,)]))
            with self.assertRaises(AssertionError):
                judge.witnesses(dict(state, sha="bad"))

    def test_temporal_routes_and_controls(self):
        future = dict(first=3, atoms=[2])
        q = dict(kind="positive", qid=0, first=1, paths=[dict(first=1, atoms=[1]), future],
                 benchmark=dict(category=1))
        records = [q, dict(q, first=3, qid=1, paths=[future]), dict(q, kind="excluded", qid=2),
                   dict(q, qid=3, kind="negative", benchmark=dict(category=5, adversarial_answer=" Not mentioned ")),
                   dict(q, qid=4, kind="negative", benchmark=dict(category=5, adversarial_answer="red"))]
        ev = {2: ([(0,)], [])}
        with patch.object(judge, "witnesses", return_value=ev), patch.object(judge, "panel", return_value=records):
            early = dict(h="online", step=2)
            self.assertEqual([row[0] for row in judge.cases(early)], [0, 4])
            self.assertEqual(judge.fullstatus(early), {0: "M"})
            self.assertEqual(judge.fullstatus(dict(early, step=3)), {0: "E", 1: "E"})

    def test_clash_and_alternatives(self):
        starts = {1: (1, 2), 2: (3, 9), 3: (4, 9)}
        route = [[1], [2, 3]]
        expected = [("M", 0), ("E", 1), ("C", 0), ("C", .5), ("E", 1)]
        self.assertEqual([judge.grade(route, starts, i) for i in range(5)], expected)

    def test_exact_and_overflow(self):
        info = [(0, "positive", 1, 1, [[1]], {1: ([(1,)], [])})]
        order = np.array([[0, 1, 2]])
        for first, second, k in [(127, 1, 2), (128, 1, 1), (129, 1, 0)]:
            row = judge.answers(info, order, np.array([first, second, 1]))[0]
            self.assertEqual(row[6][len(common.K)], k)
            self.assertEqual(row[4][1+len(common.K)], "E" if k == 2 else "M")
        row = judge.answers(info, order, np.array([1, 1, 1]), [0])[0]
        self.assertEqual(row[4], "E" + "M" * (len(common.CUTS)-1))
        self.assertEqual(sum(row[7]), 0)
        empty = [(0, "positive", 1, 1, [[1]], {1: ([], [])})]
        row = judge.answers(empty, np.empty((1, 0), dtype=int), np.array([], dtype=int))[0]
        self.assertEqual(row[4], "M" * len(common.CUTS))

    def test_direct_set_oracle(self):
        rng = np.random.default_rng(17)
        for n in [3, 7, 21, 44]:
            def groups():
                return [tuple(rng.choice(n, size=int(rng.integers(1, 4)), replace=False))
                        for _ in range(rng.integers(4))]
            costs = rng.integers(1, 96, n)
            ranks = np.stack([rng.permutation(n) for _ in range(24)])
            limits = rng.integers(0, n + 1, len(ranks))
            info = [(i, "positive", 1, 1, [[1, 2], [1, 3, 4]], {a: (groups(), groups()) for a in range(1, 5)})
                    for i in range(len(ranks))]
            actual = judge.answers(info, ranks, costs, limits)
            for row, item in zip(actual, info):
                i, paths, atoms = row[0], item[4], item[5]
                picks = prefixes(costs, ranks[i], limits[i])
                oracle = [independent_score(paths, atoms, ids) for ids in [range(n)] + picks]
                self.assertEqual(row[4], "".join(k for k, _ in oracle))
                self.assertEqual(row[5], [round(f, 7) for _, f in oracle])
                self.assertEqual(row[6], list(map(len, picks)))
                self.assertEqual(row[7], [sum(costs[j] for j in ids) for ids in picks])
            for summary in judge.summarize(actual, {}):
                self.assertEqual(summary["n"], sum(summary[k] for k in ("ok", "missing", "lost", "conflict")))


class Ranking(unittest.TestCase):
    texts = ["2 June, 2023 Max| Went to the park.", "2 June, 2023 Ana| Nice!",
             "2 June, 2023 Max| Returning tomorrow.", "3 June, 2023 Ana| I'm in Berlin."]

    def test_date_boundaries_and_order(self):
        pairs = spans.groups(self.texts, "pair")
        self.assertEqual(pairs, [(0, 1), (1, 2), (3,)])
        self.assertEqual(policies.flatten([[1, 0, 2]], pairs, 4).tolist(), [[1, 2, 0, 3]])
        z = policies.spread(self.texts, np.array([[0., 0., 0., 20.]]))
        self.assertEqual(z.tolist(), [[0., 0., 0., 20.]])
        _, lim = policies.dycp(self.texts, np.ones((1, 3)), lambda r: [])
        self.assertEqual(lim, [0])

    def test_hidden_logits_not_used(self):
        seed = np.array([[0]])
        base = np.array([[1., .5, .3, .1]], dtype="f")
        single = np.array([[2., 90., 90., 90.]], dtype="f")
        pair = np.array([[5., 99., 99.]], dtype="f")
        for mode in ("max", "transfer", "directed", "lift"):
            y = policies.exchange(self.texts, single, pair, seed, base, mode)
            mask = lambda a: np.where(np.arange(a.shape[1]) == 0, a, -10000.)
            z = policies.exchange(self.texts, mask(single), mask(pair), seed, base, mode)
            np.testing.assert_allclose(y, z)
            self.assertEqual(set(spans.order(y)[0, :2]), {0, 1})

    def test_quantized_key_roundtrip(self):
        x = np.random.default_rng(17).standard_normal((3, 384)).astype("f2")
        for bits in [16, 8, 4, 1]:
            rec, data = policies.quant(x, bits)
            self.assertEqual(len(data), x.size*bits//8 + (6 if bits in (4, 8) else 0))
            if bits == 16:
                dec = np.frombuffer(data, "<f2").reshape(x.shape)
            elif bits == 1:
                dec = (2*np.unpackbits(np.frombuffer(data, "u1")).astype("f")-1).reshape(x.shape)/384**.5
            else:
                scale = np.frombuffer(data[-6:], "<f2").astype("f")[:, None]
                if bits == 8:
                    out = np.frombuffer(data[:-6], "i1")
                else:
                    raw = np.frombuffer(data[:-6], "u1")
                    out = np.column_stack([raw >> 4, raw & 15]).astype(int) - 8
                dec = out.reshape(x.shape)*scale
            np.testing.assert_allclose(rec, dec, atol=1e-7)

    def test_storage_and_payload(self):
        lines = self.texts+["!literal @header", "@literal header", "text", "2 June, 2023 A| Hey!"]
        self.assertEqual(memory.unpack(memory.pack(lines)), lines)
        for mode in ["old", "fifo", "random", "detail", "density", "diverse", "rare", "long"]:
            for cap in [1, 20, 42, 1000]:
                chosen = store.choose(lines[:2], lines[2:], cap, mode)
                self.assertLessEqual(memory.tokens(memory.pack(chosen)), cap)
                self.assertLessEqual(collections.Counter(chosen), collections.Counter(lines))
                self.assertEqual(chosen, sorted(chosen, key=lines.index))
        for _, ranking, _, _, _ in compare.variants(self.texts, ["Berlin", "park"], "mock", {}):
            self.assertTrue((np.sort(ranking, axis=1) == np.arange(len(self.texts))).all())


class LocalAudit(unittest.TestCase):
    def test_tail_sensitivity(self):
        """Compare two fallback tie precisions. No model scores or candidates change."""
        tally = collections.defaultdict(collections.Counter)
        for h in common.DEV:
            root = Path("emb", "dev", h)
            if not (root/"ce.npz").exists():
                self.skipTest("requires the cached dev reranker")
            with np.load(root/"ce.npz") as c, np.load(root/"mini.npz") as z:
                qs = common.read(f"jobs/dev/{h}.json")["qs"]
                for arm in ["raw_all", "event_all", "atom_all"]:
                    key = ("raw" if arm == "raw_all" else arm) + "__"
                    state = common.read(f"snap/{h}/{arm}.json")
                    records = state["records"]
                    info = [it for it in judge.cases(state) if it[1] == "positive"]
                    bm = spans.lexical(spans.invindex(records), qs)
                    hybrid = common.norm(bm) + common.norm(z["Q"] @ z[key+"one"].astype("f").T)
                    costs = np.array([memory.tokens(t+"\n") for t in records])
                    scores = c[key+"one"]
                    for width in (8, 16, 32):
                        ix = c[key+"hy"][:, :width]
                        def rerank(dtype):
                            tail = hybrid.astype(dtype)
                            y = np.full_like(tail, -1e4) + .01*tail
                            yy = np.arange(len(ix))[:, None]
                            y[yy, ix] = scores[yy, ix]
                            return spans.order(y)
                        low, high = rerank("f"), rerank("d")
                        self.assertTrue(np.array_equal(low[:, :width], high[:, :width]))
                        for i, _, _, _, paths, atoms in info:
                            for budget in [256, 1000]:
                                def select(row):
                                    k = np.searchsorted(costs[row].cumsum(), budget, side="right")
                                    return set(row[:k])
                                old, new = select(low[i]), select(high[i])
                                e = independent_score(paths, atoms, old)[0] == "E"
                                f = independent_score(paths, atoms, new)[0] == "E"
                                tally[width, budget].update(n=1, beyond=int(len(old)>width),
                                                           changed=int(old != new), gained=int(f and not e), lost=int(e and not f))
        for k, cnt in sorted(tally.items()):
            print("Dev tail sensitivity", k, dict(cnt))

    def test_question_identity_and_projection(self):
        count = 0
        for h in common.DEV + common.TEST:
            name = "dev" if h in common.DEV else "test"
            path = Path("jobs", name, h+".json")
            if not path.exists():
                self.skipTest("requires local dev/test projection caches")
            job = common.read(path)
            self.assertEqual(set(job), {"h", "arms", "qs"})
            for x in job["arms"].values():
                self.assertEqual(set(x), {"records", "sha"})
            ref = judge.panel(h)
            self.assertEqual(sorted(i["qid"] for i in ref), list(range(len(job["qs"]))))
            for i in ref:
                self.assertEqual(i["benchmark"]["question"], job["qs"][i["qid"]])
            count += len(ref)
        print("Question identities checked", count)

    def test_replay_dev(self):
        count = exact = 0
        for arm in ["raw_all", "event_density1000", "atom_diverse1000", "raw_fifo1000"]:
            folder = "main_dev" if arm == "raw_all" else "caps_dev"
            audit = Path("tables", folder, "audit", "26", arm, "bm25.jsonl.gz")
            if not audit.exists():
                self.skipTest("requires the development audit cache")
            state = common.read(f"snap/26/{arm}.json")
            self.assertEqual(state["sha"], common.sha(state["memory"]))
            records = memory.passages(memory.unpack(state["memory"]))
            self.assertEqual(records, state["records"])
            self.assertEqual(memory.tokens(state["memory"]), state["tokens"])
            if arm != "raw_all":
                self.assertLessEqual(state["tokens"], 1000)
            # Reconstruct witness sets from original indices without judge.witnesses.
            src = state["base"]
            if src == "raw":
                parent = common.read("snap/26/raw.json")
                ev = judge.original("26")[parent["source_key"]]["evidence"]
            else:
                parent = common.read(f"snap/26/{src}_all.json")
                ev = common.read(f"review/26/{src}_all.json")
            self.assertEqual(len(records), len(set(records)))
            ids = {v: i for i, v in enumerate(records)}
            def remap(group):
                ls = [parent["records"][i-1] for i in group]
                return [ids[t] for t in ls] if all(t in ids for t in ls) else None
            witnesses = {int(a): [[p for g in groups if (p := remap(g))] for groups in both] for a, both in ev.items()}
            refs = {q["qid"]: q for q in judge.panel("26")}
            qs = common.read("jobs/dev/26.json")["qs"]
            rank = spans.order(spans.lexical(spans.invindex(records), qs))
            cost = [memory.tokens(t+"\n") for t in records]
            with gzip.open(audit, "rt") as f:
                for row in map(json.loads, f):
                    i = row[0]
                    paths = [p["atoms"] for p in refs[i]["paths"] if p["first"] <= state["step"]]
                    atoms = {a: witnesses.get(a, ([], [])) for p in paths for a in p}
                    selected = prefixes(cost, rank[i], len(records))
                    expected = [independent_score(paths, atoms, g) for g in [range(len(records))] + selected]
                    self.assertEqual(row[4], "".join(code for code, _ in expected))
                    self.assertEqual(row[6], [len(g) for g in selected])
                    self.assertEqual(row[7], [sum(cost[j] for j in g) for g in selected])
                    self.assertEqual(row[-1], rank[i, :max(row[6])].tolist())
                    count += 1
                    if count % 13 == 1:
                        for j, budget in enumerate(common.B, len(common.K)):
                            payload = memory.plain(records[k] for k in selected[j])
                            self.assertEqual(memory.tokens(payload), row[7][j])
                            self.assertLessEqual(memory.tokens(payload), budget)
                            exact += 1
        self.assertGreater(count, 0)
        print("Cached audit rows checked", count, "direct re-encodings", exact)


if __name__ == "__main__":
    unittest.main(verbosity=2)
