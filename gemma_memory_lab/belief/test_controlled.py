import unittest
from collections import Counter, defaultdict

from belief.controlled import CHANGES, DOMAINS, NONCHANGES, generate


class ControlledTests(unittest.TestCase):
    def test_disjoint_reproducible(self):
        with self.assertRaises(ValueError):
            list(generate(5))
        rows = list(generate())
        self.assertEqual(rows, list(generate(120, 17)))
        self.assertNotEqual(rows, list(generate(120, 18)))
        self.assertEqual(len({x["id"] for x, _ in rows}), 480)
        self.assertEqual(len({(x["question"], tuple(x["memories"])) for x, _ in rows}), 480)
        counts = Counter()
        for x, y in rows:
            self.assertEqual(set(x), {"id", "group", "question", "initial", "memories", "choices"})
            self.assertEqual(set(y), {"id", "labels"})
            self.assertEqual(x["id"], y["id"])
            split = x["group"].split("-")[0]
            counts[split] += 1
            self.assertEqual(
                [
                    k
                    for k, domains in DOMAINS.items()
                    if any(prop in x["question"] for _, prop, _ in domains)
                ],
                [split],
            )
        self.assertEqual(counts, {"train": 288, "dev": 96, "test": 96})

    def test_counterfactual_quartets_and_every_prefix(self):
        by_group = defaultdict(list)
        for x, y in generate(20, 6):
            by_group[x["group"]].append((x, y))
        endings = set()
        for group in by_group.values():
            self.assertEqual(len(group), 4)
            self.assertEqual(
                len({(x["question"], tuple(x["choices"]), *x["memories"][:2]) for x, _ in group}), 1
            )
            pairs = defaultdict(list)
            for x, y in group:
                a, b, focus, end = x["memories"]
                target = x["question"].split(" for ")[1][:-1]
                old = next(m.split(" is ")[1][:-1] for m in (a, b) if target in m)
                new = next(c for c in x["choices"] if c in end)
                ending = end.replace(new, "{}")
                endings.add(ending)
                changed = target in focus and ending in CHANGES
                labels = [x["choices"][j] for j in y["labels"]]
                self.assertEqual(
                    labels,
                    [
                        "Unknown",
                        old if target in a else "Unknown",
                        old,
                        old,
                        new if changed else old,
                    ],
                )
                pairs[end].append(labels[-1])
            # Each exact final sentence appears twice. Only a real update
            # to the queried object should change its value.
            self.assertEqual(sorted(map(len, pairs.values())), [2, 2])
            self.assertEqual(sorted(len(set(v)) for v in pairs.values()), [1, 2])
        self.assertEqual(endings, set(CHANGES + NONCHANGES))
