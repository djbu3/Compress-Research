import unittest
from io import BytesIO
from itertools import combinations, product

from study import (FAMILIES, WIDTHS, COLS, make_history, query, patterns,
                   update, compress, decode, encode)
from codec import rank_set, unrank_set, advance, unpack


def brute(history, k):
    # Independently construct support by materializing all legal yes/no queries.
    vocab = [sorted(set(v)) for v in zip(*history)]
    queries = [(cols, vals) for width in range(1,k+1) for cols in COLS[width]
               for vals in product(*(vocab[c] for c in cols))]
    def support(rows):
        return {i for i, (cols, vals) in enumerate(queries)
                if any(tuple(r[c] for c in cols) == vals for r in rows)}
    gold = support(history)
    optional = sorted(set(history) - {history[-1]})
    return min(len(encode(s + (history[-1],))) for n in range(len(optional)+1)
               for s in combinations(optional, n)
               if support(s + (history[-1],)) == gold)


def gap_history(d):
    start = (0,) * (2*d)
    specialists = [tuple(int(i != j) for j in range(d)) +
                   tuple(2 * int(i == j) for j in range(d)) for i in range(d)]
    last = (1,) * d + (2,) * d
    return (start, *specialists, last)


def minimum_rows(rows):
    def signature(s):
        return {(i,v) for r in s for i,v in enumerate(r)}
    return min(n+1 for n in range(len(rows)) for s in combinations(rows[:-1], n)
               if signature(s + (rows[-1],)) == signature(rows))


class WitnessTests(unittest.TestCase):

    def test_minimum_bytes(self):
        for family in FAMILIES:
            for seed in range(3):
                h = tuple(make_history(family, seed, 7))
                for k in WIDTHS:
                    self.assertEqual(len(compress(h,k,"exact")), brute(h,k))

    def test_counterfactual_negatives(self):
        h = (("Park","Tue","8","A"), ("Hall","Wed","8","B"))
        for mode in ("exact", "greedy", "distinct"):
            b = compress(h, 2, mode)
            self.assertTrue(query(b,(0,1),("Park","Tue")))
            self.assertFalse(query(b,(0,1),("Park","Wed")))
            self.assertFalse(query(b,(0,1),("Hall","Thu")))
            self.assertEqual(decode(b)[-1], h[-1])
        self.assertFalse(query(compress(h,2,"latest"),(0,1),("Park","Tue")))

    def test_parity_same_current(self):
        common = (("x",)*4,)
        h = [tuple(tuple(map(str,r)) + ("z",) for r in product((0,1),repeat=3)
                   if sum(r)%2 == b) + common for b in (0,1)]
        self.assertEqual(patterns(h[0],2), patterns(h[1],2))
        self.assertNotEqual(patterns(h[0],3), patterns(h[1],3))
        self.assertEqual([query(encode(rows), (0,1,2),("0",)*3) for rows in h],
                         [True,False])

    def test_prefix_gap(self):
        rows = tuple(map(tuple, ("0000","0001","0010","0011")))
        b = b"[]"
        for r in rows:
            b = update(b,r,1,"exact")
        self.assertEqual(len(decode(b)), 3)
        self.assertEqual(len(decode(compress(rows,1,"exact"))), 2)
        for d in range(2,11):
            h = gap_history(d)
            self.assertEqual(minimum_rows(h[:-1]),d)
            self.assertEqual(minimum_rows(h[1:]),d+1)
            self.assertEqual(minimum_rows(h),2)

    def test_combinadic(self):
        for n in range(10):
            for m in range(n+1):
                for s in combinations(range(n),m):
                    self.assertEqual(sorted(unrank_set(BytesIO(rank_set(s,n)),n)),list(s))

    def test_replay(self):
        h = (("梅","t","12","a"*200), ("Jay","w","10","X"),
             ("梅","t","12","a"*200))
        for k in range(5):
            b = b""
            for row in h:
                b = advance(b,row,k)
            latest, code, info = unpack(b)
            self.assertEqual(latest,h[-1])
            self.assertEqual(code,k)
            self.assertEqual(info,patterns(h,k) if k else h)


if __name__ == "__main__":
    unittest.main()
