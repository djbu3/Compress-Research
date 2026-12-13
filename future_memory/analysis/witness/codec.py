"""Self-contained binary codec control. Schema of four fields known to both ends."""
from io import BytesIO
from math import comb, prod
from time import perf_counter_ns as ns
from collections import Counter
import platform
import resource

from study import (COLS, FAMILIES, WIDTHS, make_history, patterns, write_csv,
                   decode, encode, update)


def varint(n):
    assert n >= 0
    return bytes([(n & 127) + 128]) + varint(n >> 7) if n >= 128 else bytes([n])


def get_varint(src):
    b = src.read(1)[0]
    return b if b < 128 else b - 128 + (get_varint(src) << 7)


def nbytes(possibilities):
    return ((possibilities - 1).bit_length() + 7) // 8


def rank_set(ids, n):
    # Set of zero-based IDs among n positions in colex order.
    vals = sorted(ids)
    m = len(vals)
    r = sum(comb(x, i) for i, x in enumerate(vals, 1))
    return varint(m) + r.to_bytes(nbytes(comb(n, m)), "big")


def unrank_set(src, n):
    m = get_varint(src)
    r = int.from_bytes(src.read(nbytes(comb(n, m))), "big")
    assert r < comb(n, m)
    out = []
    for i in range(m, 0, -1):
        lo, hi = i - 1, n
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if comb(mid, i) <= r:
                lo = mid
            else:
                hi = mid
        out.append(lo)
        r -= comb(lo, i)
        n = lo
    return out


def index_of(dictionary, cols, values):
    z = 0
    for c, v in zip(cols, values, strict=True):
        z = z * len(dictionary[c]) + dictionary[c].index(v)
    return z


def value_of(dictionary, cols, z):
    out = []
    for c in reversed(cols):
        z, i = divmod(z, len(dictionary[c]))
        out.append(dictionary[c][i])
    return tuple(reversed(out))


def pack(current, k, info):
    # k=0 stores a sequence. k>0 stores projected support sets.
    fields = [set() for _ in current]
    if k:
        for cols, values in info:
            for c, v in zip(cols, values, strict=True):
                fields[c].add(v)
    else:
        fields = [set(x) for x in zip(*info)]
    dictionary = [[v] + sorted(field - {v}) for v, field in zip(current, fields, strict=True)]
    out = bytearray([k])
    for field in dictionary:
        out.extend(varint(len(field)))
        for v in field:
            data = v.encode()
            out.extend(varint(len(data)))
            out.extend(data)
    if k == 0:
        assert info[-1] == current
        n = prod(map(len, dictionary))
        x = 0
        for row in info[:-1]:
            x = x * n + index_of(dictionary, range(4), row)
        out.extend(varint(len(info)))
        out.extend(x.to_bytes(nbytes(n ** (len(info)-1)), "big"))
    elif k > 1:
        for cols in COLS[k]:
            n = prod(len(dictionary[c]) for c in cols)
            ids = {index_of(dictionary, cols, values) for key, values in info if key == cols}
            ids.remove(0)  # Latest must occur.
            out.extend(rank_set((v - 1 for v in ids), n - 1))
    return bytes(out)


def unpack(blob):
    src = BytesIO(blob)
    k = src.read(1)[0]
    dictionary = [[src.read(get_varint(src)).decode() for _ in range(get_varint(src))]
                  for _ in range(4)]
    current = tuple(d[0] for d in dictionary)
    if k == 0:
        count = get_varint(src)
        x = int.from_bytes(src.read(), "big")
        rows = [current]
        n = prod(map(len, dictionary))
        for _ in range(count - 1):
            x, i = divmod(x, n)
            rows.append(value_of(dictionary, range(4), i))
        return current, k, tuple(reversed(rows))
    pats = set()
    for cols in COLS[k]:
        n = prod(len(dictionary[c]) for c in cols)
        ids = range(n - 1) if k == 1 else unrank_set(src, n - 1)
        pats.add((cols, value_of(dictionary, cols, 0)))
        for i in ids:
            pats.add((cols, value_of(dictionary, cols, i + 1)))
    assert not src.read()
    return current, k, pats


def advance(blob, row, k, subset=False):
    if blob:
        _, previous_k, info = unpack(blob)
        assert previous_k == (4 if subset else k)
    else:
        info = set() if k else ()
    if not k:
        return pack(row, 0, info + (row,))
    if subset:
        prev = encode([r for _, r in sorted(info)])
        rows = decode(update(prev, row, k, "exact"))
        return pack(row, 4, patterns(rows, 4))
    return pack(row, k, info | patterns((row,), k))


def case(history, family, seed):
    res = dict(family=family, seed=seed)
    labels = {"ordered": (0, False), "distinct": (4, False)}
    for k in WIDTHS:
        labels["direct" + str(k)] = k, False
        labels["subset" + str(k)] = k, True
    for name, (k, subset) in labels.items():
        blob = b""
        elapsed = 0
        traffic = 0
        for t, row in enumerate(history, 1):
            start = ns()
            blob = advance(blob, row, k, subset)
            elapsed += ns() - start
            traffic += len(blob)
            current, code, info = unpack(blob)
            assert current == row
            if not k:
                assert info == history[:t]
            elif subset:
                assert patterns([r for _, r in info], k) == patterns(history[:t], k)
                assert info <= patterns(history[:t], 4)
            else:
                assert info == patterns(history[:t], k)
        res[name] = len(blob)
        res[name + "_written"] = traffic
        res[name + "_build_ns"] = elapsed
    return res


def main():
    start = ns()
    rows = []
    for family in FAMILIES:
        cases = [case(tuple(make_history(family, seed)), family, seed) for seed in range(24)]
        rows.extend(cases)
        print(family, {k: round(sum(c[k] for c in cases) / len(cases), 2)
                       for k in cases[0] if k not in ("family","seed") and "_" not in k})
    write_csv("codec.csv", rows)
    print(platform.python_version(), platform.machine())
    print("process peak KiB (Linux)", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print("elapsed seconds", (ns() - start) / 1e9)


if __name__ == "__main__":
    main()
