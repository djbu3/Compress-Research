"""Create compact tables from recorded runs without rerunning clocks."""
from csv import DictReader

with open("summary.csv") as f:
    summaries = list(DictReader(f))
with open("codec.csv") as f:
    packed = list(DictReader(f))
print("|family|k|distinct|offline greedy|offline optimum|stream greedy|stream exact|stream exact > opt|saving %|update µs|lookup µs|")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for r in summaries:
    modes = ("distinct","greedy","exact","online_greedy","online_exact")
    v = [float(r[m+"_final_bytes"]) for m in modes]
    times = [float(r["online_exact_"+t+"_ns"])/1000 for t in ("build","lookup")]
    print(f'|{r["family"]}|{r["k"]}|' + "".join(f"{x:.2f}|" for x in v)
          + f'{r["online_exact_above_opt"]}/24|{100*(1-v[-1]/v[0]):.1f}|'
          + "".join(f"{x:.1f}|" for x in times))
print()
print("|family|ordered|distinct|direct1|direct2|direct3|subset1|subset2|subset3|direct2 larger than distinct|subset2 smaller than distinct|")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for family in dict.fromkeys(r["family"] for r in packed):
    runs = [r for r in packed if r["family"] == family]
    modes = ("ordered","distinct","direct1","direct2","direct3","subset1","subset2","subset3")
    vals = [sum(int(r[m]) for r in runs)/len(runs) for m in modes]
    more = sum(int(r["direct2"]) > int(r["distinct"]) for r in runs)
    less = sum(int(r["subset2"]) < int(r["distinct"]) for r in runs)
    print(f"|{family}|" + "".join(f"{v:.2f}|" for v in vals) + f"{more}/24|{less}/24|")
