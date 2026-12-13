"""Independently check unique-optimum reversals and the empirical summaries."""
from csv import DictReader
from itertools import combinations, permutations, product
from random import Random
from statistics import mean
from time import process_time
from experiment import (CUT, STOP, WIDTHS, FAMILIES, decode, encode, patterns,
                        compress, update, augment)


def optimum(rows):
    others = sorted(set(rows)-{rows[-1]})
    for n in range(len(others)+1):
        possible = [items+(rows[-1],) for items in combinations(others,n)
                    if patterns(items+(rows[-1],),1) == patterns(rows,1)]
        if possible:
            selected = decode(compress(rows,1,"exact"))
            assert selected in possible
            return selected,len(possible)==1


def enumerate_small():
    rows = [tuple(x+"00") for x in ("00","01","10","11")]
    offered = unique = reverse = 0
    for initial in permutations(rows,3):
        base,ok = optimum(initial)
        if len(base) != 2 or not ok:
            continue
        extra, = set(initial) - set(base)
        enriched = decode(augment(encode(base),extra))
        for a,b in product(rows,repeat=2):
            offered += 1
            s, ok1 = optimum(base+(a,))
            v, ok2 = optimum(enriched+(a,))
            ss, ok3 = optimum(s+(b,))
            vv, ok4 = optimum(v+(b,))
            assert len(v) <= len(s)
            if all((ok1,ok2,ok3,ok4)):
                unique += 1
                if len(v)<len(s) and len(vv)>len(ss):
                    reverse += 1
            if initial==tuple(rows[:3]) and a==rows[3] and b==rows[2]:
                assert ok1 and ok2 and ok3 and ok4
                assert len(v) < len(s) and len(vv) > len(ss)
                for name,seq in (("skip",(base,s,ss)),("extra",(enriched,v,vv))):
                    print(name, [" ".join("".join(r[:2]) for r in state) for state in seq])
    print("eligible unique reverse",offered,unique,reverse)


def verify_and_bootstrap():
    with open("policies.csv") as f:
        policies = list(DictReader(f))
    with open("candidates.csv") as f:
        candidates = list(DictReader(f))
    for row in policies + candidates:
        sizes = [float(row[f"t{t}"]) for t in range(1,STOP+1)]
        assert abs(sum(sizes[CUT-1:]) - float(row["area"])) < 1e-8
        assert abs(sum(sizes) - float(row["full_area"])) < 1e-8
        # Expected maximum over a uniform row draw need not equal max of mean path.
        if row.get("policy") != "uniform":
            assert max(sizes[CUT-1:])==float(row["peak"])
            assert max(sizes)==float(row["full_peak"])
        assert sizes[-1]==float(row["final"])
    p = {(r["family"],int(r["seed"]),int(r["k"]),r["policy"]):r for r in policies}
    for f in (*FAMILIES,"designed"):
        for seed in range(24):
            for k in (WIDTHS if f != "designed" else (1,)):
                key = f,seed,k
                skip = p[key+("skip",)]
                by_area = p[key+("best_area",)]
                by_final = p[key+("best_final",)]
                matching = [r for r in candidates if
                            (r["family"],int(r["seed"]),int(r["k"])) == key]
                assert int(skip["choices"]) == len(matching)
                assert int(by_area["area"]) == min(int(r["area"]) for r in matching+[skip])
                assert int(by_final["final"]) == min(int(r["final"]) for r in matching+[skip])
                if f == "designed":
                    assert p[key+("heuristic",)]["area"] == by_area["area"]
    rng = Random(9102)
    ids = [rng.choices(range(24),k=24) for _ in range(5000)]
    for method in ("heuristic","uniform","best_area","best_final","rolling"):
        for target in ("area","final"):
            savings = [mean(float(p[f,i,k,method]["saved_"+target])
                            for f in FAMILIES for k in WIDTHS) for i in range(24)]
            values = sorted(sum(savings[i] for i in sample)/24 for sample in ids)
            print(method,target,"saving and CI",
                  *(round(x,3) for x in (mean(savings),values[124],values[4874])))
    small = [r for r in candidates if r["family"] != "designed"]
    print("strict reversals in original screen",
          sum(int(r["saved_next"])>0 and int(r["saved_final"])<0 for r in small))


if __name__=="__main__":
    start = process_time()
    enumerate_small()
    verify_and_bootstrap()
    print("checks passed, CPU seconds",process_time()-start)
