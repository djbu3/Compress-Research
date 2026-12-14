"""Checks on public counterfactuals, independent of all model outputs."""
from collections import defaultdict,Counter
import unittest

from equal_total import make,public
from report_swap import generate
from revisions import make as books,project
from state_test import make as predicate
from pair_sources import same,different
from review import candidates


class Checks(unittest.TestCase):
    def test_swap_preserves_words(self):
        twins=defaultdict(list)
        for c in generate():
            if c.layout=="project":
                continue
            twins[c.block,c.axis,c.task,c.layout].append(c)
        for a,b in twins.values():
            self.assertEqual(Counter(a.prompt[1].split()),Counter(b.prompt[1].split()))
            self.assertEqual(a.gold()!=b.gold(),a.task=="report")

    def test_equal_total(self):
        groups=defaultdict(dict)
        for c in make("partition"):
            if c.task!="balance":
                continue
            self.assertEqual(public(c.prompt),(c.initial,c.charges))
            self.assertEqual(sum(c.applies),c.size)
            groups[c.block][c.size]=sum(v for v,b in zip(c.charges,c.applies,strict=True) if b)
        for g in groups.values():
            self.assertEqual(g[0],0)
            self.assertEqual(g[1],g[2])
            self.assertEqual(g[1]+g[2],g[3])

    def test_versions(self):
        for c in books():
            log=c.prompt[1].splitlines()[:-1]
            if c.layout=="folded":
                self.assertEqual(project(log),log)
            def normalized(lines):
                # Report order can change serialization, never the resolved field values.
                return {frozenset(x.split(" | ")) for x in project(lines)}
            self.assertEqual(normalized(log),normalized(log[::-1]))
            self.assertFalse(set(c.gold)&set(c.obsolete))
        with self.assertRaises(ValueError):
            project(["1 | v2 | a=x","1 | v2 | a=y"])

    def test_complement(self):
        trials,prompts=predicate()
        self.assertEqual(len(prompts),len(trials)*7)
        for source in (same(11,2),different(724,10)):
            for (first,last),target in source:
                self.assertEqual(first[1].rsplit("\n",1)[0],last[1].rsplit("\n",1)[0])
                self.assertIn(target,(0,1))

    def test_candidates(self):
        self.assertEqual(candidates(dict(status="ok",text="None.")),[])
        self.assertIsNone(candidates(dict(status="incomplete")))
        self.assertEqual(candidates(dict(status="ok",text="1. Ruby\n- Gold\nruby")),["Ruby","Gold"])


if __name__=="__main__":
    unittest.main()
