#!/usr/bin/env python3
"""Finite audits of GAP.md with standard Python. Run with assertions enabled."""
from fractions import Fraction
from itertools import combinations, product
from math import factorial, isqrt


def lines(q):
    # For GF(4), binary coefficients modulo X^2+X+1. Other tests use primes.
    def affine(a, x, b):
        if q != 4:
            return (a*x + b) % q
        p = (x if a & 1 else 0) ^ (x << 1 if a & 2 else 0)
        return p ^ (7 if p & 4 else 0) ^ b

    return [sum(1 << (q*x + affine(a, x, b)) for x in range(q))
            for a, b in product(range(q), repeat=2)]


def audit(q):
    rows = lines(q)
    n = q*q
    full = (1 << n) - 1  # n columns and n indicator rows
    assert len(set(rows)) == n and all(r.bit_count() == q for r in rows)
    assert all((a & b).bit_count() <= 1 for a, b in combinations(rows, 2))
    # Enumerate every subset of the prefix and its observed values in each column.
    ones, zeros = [0] * (full + 1), [0] * (full + 1)
    for s in range(1, full + 1):
        bit = s & -s
        r = rows[bit.bit_length() - 1]
        ones[s] = ones[s ^ bit] | r
        zeros[s] = zeros[s ^ bit] | (full ^ r)
    latest = 1 << (n - 1)
    feasible = [s for s in range(latest, full+1) if ones[s] == zeros[s] == full]
    assert min(s.bit_count() for s in feasible) == q
    # For each possible arrival, compute the best legal successor of every state.
    # Enumerating all states also covers states unreachable by any given policy.
    miss, least_miss = 0, n + 2
    worst = {s: Fraction(s.bit_count(), q) for s in feasible}
    # Candidate optimal randomized strategy for the two checkpoints.
    classes = [latest | (((1 << q)-1) << (q*a)) for a in range(q)]
    assert all(s in feasible for s in classes)
    bound = Fraction(q*q + 2*q + 2, 3*q + 2)
    small = Fraction(sum(s.bit_count() for s in classes), q)
    all_prob = (q*bound - small) / (n - small)
    assert 0 <= all_prob <= 1
    assert (all_prob*n + (1-all_prob)*small) / q == bound
    for j, target in enumerate(rows):
        current = full ^ target
        # At q=2 a complement can match a prefix row. Count its value once.
        duplicate = 1 << rows.index(current) if current in rows else 0
        best = [n + 2] * (full + 1)
        for s in range(full + 1):
            if (ones[s] | current) == full and (zeros[s] | target) == full:
                best[s] = 1 + (s & ~duplicate).bit_count()
        # Subset minimum transform. The mandatory current is included throughout.
        for k in range(n):
            bit = 1 << k
            for s in range(full + 1):
                if s & bit and best[s ^ bit] < best[s]:
                    best[s] = best[s ^ bit]
        assert best[full] == 2
        class_cost = Fraction(sum(best[s] for s in classes), 2*q)
        assert all_prob + (1-all_prob)*class_cost <= bound
        for s in feasible:
            assert 2 <= best[s] <= s.bit_count() + 1
            if s & (1 << j):
                assert best[s] == 2
            else:
                miss += 1
                least_miss = min(least_miss, best[s])
                assert best[s] >= q + 1
            worst[s] = max(worst[s], Fraction(best[s], 2))
    # Check the two-point lower envelope against every deterministic state.
    # The random target is uniform over the n-1 nonlatest prefix rows.
    stop_weight = Fraction(q, 3*q + 2)
    for s in feasible:
        b = s.bit_count()
        prefix_ratio = Fraction(b, q)
        next_ratio = 1 + Fraction((q-1)*(n-b), 2*(n-1))
        assert stop_weight*prefix_ratio + (1-stop_weight)*next_ratio == bound
    assert min(worst.values()) == Fraction(q+1, 2)
    print(q, n, len(feasible), len(feasible)*n, miss, least_miss,
          min(worst.values()), bound)


def encode(rows, current, protected):
    # Store the membership mask as a permutation rank, leaving current last.
    earlier = sorted(rows - {current})
    if len(rows) <= 5:
        return (*earlier, current)
    rank = sum(1 << i for i, r in enumerate(sorted(rows)) if r in protected)
    perm = []
    while earlier:
        digit, rank = divmod(rank, factorial(len(earlier)-1))
        perm.append(earlier.pop(digit))
    return (*perm, current)


def decode(state):
    if len(state) <= 5:
        return set(state)
    earlier = sorted(state[:-1])
    rank = 0
    for r in state[:-1]:
        rank = rank*len(earlier) + earlier.index(r)
        earlier.remove(r)
    return {r for i, r in enumerate(sorted(state)) if rank & (1 << i)}


def pairs(rows):
    return {item for r in rows for item in enumerate(r)}


def advance(state, current, threshold):
    protected = decode(state)
    candidates = set(state) | {current}
    if len(pairs([current]) - pairs(protected)) >= threshold:
        protected.add(current)
    kept = protected | {current}
    for col, value in sorted(pairs(candidates) - pairs(kept)):
        kept.add(min(r for r in candidates if r[col] == value))
    return encode(kept, current, protected)


def audit_upper():
    # Exhaust all flag masks and current choices for the first four encoded sizes.
    for n in range(6, 10):
        rows = set(range(n))
        for current in rows:
            for mask in range(1 << n):
                protected = {r for r in rows if mask & (1 << r)}
                assert decode(encode(rows, current, protected)) == protected
    for d, length in [(3, 5), (5, 3)]:
        alphabet = list(product(range(2), repeat=d))
        threshold = isqrt(d-1) + 1
        count = 0
        for stream in product(alphabet, repeat=length):
            state = ()
            for r in stream:
                state = advance(state, r, threshold)
            assert state[-1] == stream[-1] and set(state) <= set(stream)
            assert len(set(state)) == len(state) and pairs(state) == pairs(stream)
            count += 1
        print(f"upper d={d} length={length} ordered streams={count}")
    for q in (3, 5, 7):
        d = q*q
        as_row = lambda r: tuple((r >> i) & 1 for i in range(d))
        prefix = list(map(as_row, lines(q)))
        state = ()
        for r in prefix:
            state = advance(state, r, q)
        assert pairs(state) == pairs(prefix)
        for r in prefix:
            for current in (r, tuple(1-v for v in r)):
                out = advance(state, current, q)
                assert set(out) <= set(state) | {current} and out[-1] == current
                assert decode(state) <= decode(out)
                assert pairs(out) == pairs(prefix) and len(out) <= 2*(2*q-1)+6
        print(f"upper q={q} retained={len(state)} continuations={2*d}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    print("q d feasible_states transitions missing_target min_rows_if_missing "
          "best_worst_ratio_two_checks random_ratio_two_checks")
    for order in (2, 3, 4):
        audit(order)
    audit_upper()
