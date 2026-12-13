"""Read local results only. Run ./run research/scaling.py in locomo_discovery."""
import csv
import json
import math
import re
import statistics
from pathlib import Path


R = Path("tables/report")
def load(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def log(name):
    return Path("logs", name+".log").read_text()


def walls(name):
    return [float(t) for t in re.findall(r"^WALL ([0-9.]+)", log(name), re.M)]


def index(name, *keys):
    return {tuple(r[k] for k in keys): r for r in load(R/name)}


out = []
def add(section, item, unit, value, low="", high="", histories=7, basis=""):
    def rounded(x):
        return round(x, 6) if isinstance(x, float) else x
    out.append(dict(section=section, item=item, histories=histories, unit=unit,
                    value=rounded(value), low=rounded(low), high=rounded(high), basis=basis))


live = index("live.csv", "arm", "rank")
systems = index("systems.csv", "arm", "rank")
maintenance = index("maintenance.csv", "arm")
history = {r["arm"]: r for r in load("tables/history_test/summary.csv")}
paired = index("paired.csv", "left", "right", "cut")
writers = load(R/"writer.csv")
writerlogs = [json.loads(s) for s in log("writer_test").splitlines() if s.startswith("{")]
init = writerlogs[0]["init"]
add("measured", "writer_model_load", "GiB", float(re.search(r"Model loading took ([\d.]+) GiB", log("writer_test"))[1]))
add("measured", "writer_reserved_KV", "GiB", float(re.search(r"reserved ([\d.]+) GiB memory for KV", log("writer_test"))[1]))
add("measured", "writer_init", "s", init)
add("measured", "writer_both_cold", "s", writerlogs[-1]["wall"])
for arm in ["event", "atom"]:
    rows = [r for r in writers if r["arm"] == arm]
    costs = [r for r in writerlogs if r.get("block","").startswith(arm+":")]
    durations = [r["elapsed"]/r["n"] for r in costs]
    total = sum(r["elapsed"] for r in costs)
    work = int(maintenance[arm,]["maint"])
    assert len(rows) == 202 and math.isclose(total, float(maintenance[arm,]["gen_s"]))
    assert sum(int(r["inputs"])+int(r["outputs"]) for r in rows) == work
    add("measured", arm, "batch_s", total)
    add("measured", arm, "amortized_s_per_session", total/202, min(durations), max(durations),
        basis="mean and observed batch extremes including the last partial batch")
    add("measured", arm, "nonstop_finishes", sum(r["finish"]!="stop" for r in rows))
    for col in ["inputs","outputs","cached"]:
        add("measured", arm, col+"_tokens", sum(int(r[col]) for r in rows))
    for n in [40, 100]:
        k = round(202*n/7)
        add("projection", arm, "writer_tokens", round(k*work/202), histories=n)
        add("projection", arm, "cold_writer_min", (init+k*total/202)/60, (init+k*min(durations))/60,
            (init+k*max(durations))/60, n, "one startup and batch extremes at mean sessions per history")


cap, chunks = walls("gpu_cap_chunk")
stages = {"neural": walls("neural_test")[0], "matched": walls("extend_test")[0],
          "cap": cap, "chunks": chunks, "live": walls("live")[0], "serve": walls("serve")[0]}
for name, seconds in stages.items():
    add("measured", name, "wall_s", seconds)
add("measured", "listed_stages_plus_writer", "sum_wall_min", (sum(stages.values())+writerlogs[-1]["wall"])/60)
peaks = [int(x) for x in re.findall(r"^completed \S+ \d+ [0-9.]+ (\d+) rss",log("neural_test"), re.M)]
add("measured", "neural", "max_allocated_MiB", max(peaks)/2**20)
for arm in ["raw_all","event_density1000","event_fifo1000","event_diverse1000","event_diverse3000"]:
    for key in ["first", "final", "lost", "never", "maintenance_ms", "retention"]:
        add("measured", arm, key, float(history[arm][key]))
for arm, rank in [("raw_all", s) for s in ("bm_pair","lexpair32","pair96","hylift32","e5_spread")] + [
        ("event_density1000","mini_hy"), ("event_diverse3000","mini_hy")]:
    rec, perf = live[arm,rank], systems[arm,rank]
    tag = arm+"/"+rank
    for col in ("n","median","p95","mean","pairs","ce_tokens"):
        add("measured", tag, "live_"+col, float(rec[col]))
    for col in ("full","b256","bytes","tokens"):
        add("measured", tag, col, float(perf[col]))
    add("projection", tag, "seconds_per_10000_requests", float(rec["mean"])*10,
        histories="", basis="warm mean, serial, no queuing")
    add("projection", tag, "MiB_per_10000_states", 10000*float(perf["bytes"])/2**20,
        histories=10000, basis="payload plus persisted vector keys")


for arm in ["raw_all","event_density1000","event_diverse3000"]:
    for col in ["b256", "body", "key", "bytes"]:
        add("measured",arm+"/mini1_hy",col,float(systems[arm,"mini1_hy"][col]))
disagreements = 0
for other in ["reread","extension"]:
    data = load(other+"/checks.csv")
    disagreements += sum((r["initial"]=="E") != (r["second"]=="E") for r in data)
    for label in sorted({r["arm"]+"/"+r["rank"] for r in data}):
        rr = [r for r in data if r["arm"]+"/"+r["rank"] == label]
        add("measured", label, "E_disagreements", sum((r["initial"]=="E") != (r["second"]=="E") for r in rr),
            basis=f"{other} second model reading of {len(rr)} pairs")
add("measured", "both_audits", "E_disagreements", disagreements, basis="repeated question and system combinations")


for left, right, cut in [
    ("raw_all/ce_lift","raw_all/lexpair32","b256"),
    ("raw_all/ce_lift","raw_all/pair96","b256"),
    ("raw_all/lexpair32","raw_all/bm_pair","b256"),
    ("event_density1000/mini_hy","event_fifo1000/mini_hy","full"),
    ("event_density1000/mini_hy","event_fifo1000/mini_hy","b256"),
    ("event_density1000/mini_hy","event_diverse1000/mini_hy","full")]:
    rec = paired[left,right,cut]
    tag = f"{left} minus {right} at {cut}"
    diff = [float(v) for k,v in rec.items() if re.fullmatch(r"h\d+", k)]
    assert len(diff) == 7
    sd = statistics.stdev(diff)
    add("paired", tag, "mean_pp", statistics.mean(diff), float(rec["lo"]), float(rec["hi"]), basis="percentile bootstrap from paired.csv")
    add("paired", tag, "sample_sd_pp", sd)
    for width in [1, 2]:
        for scale in [1, 1.5]:
            add("planning", tag, "new_histories", math.ceil((1.96*sd*scale/width)**2),
                basis=f"nominal {width} pp half-width, SD multiplier {scale}")
    for n in [40,100]:
        add("planning", tag, "approx_halfwidth_pp", 1.96*sd/math.sqrt(n),
            histories=n, basis="normal approximation using paired sample SD")


for n in [40,100]:
    q = round(int(live["raw_all","lexpair32"]["n"])*n/7)
    updates = round(202*n/7)
    add("projection", "sessions","count",updates,histories=n)
    add("projection", "queries_per_method","count",q,histories=n)
    for a, b in [("lexpair32","hylift32"), ("lexpair32","bm_pair")]:
        ll = [live["raw_all",t] for t in (a,b)]
        add("projection", a+" plus "+b, "warm_min", sum(float(r["mean"]) for r in ll)*q/60000,
            histories=n, basis="serial, excludes startup and index construction")
        add("projection", a+" plus "+b, "ce_input_tokens", round(sum(float(r["ce_tokens"]) for r in ll)*q), histories=n)
    ll = [live["raw_all",t] for t in ("lexpair32","hylift32","bm_pair","pair96","e5_spread")]
    add("projection", "five_archive_rankers", "warm_min", sum(float(r["mean"]) for r in ll)*q/60000, histories=n,
        basis="lexpair32, hylift32, bm_pair, pair96, e5_spread")
    add("projection", "three_event_rankers", "warm_min", float(live["event_density1000","mini_hy"]["mean"])*q*3/60000,
        histories=n, basis="all three capped event policies assumed to match density timings")
    add("projection", "event_density1000 plus fifo plus diverse", "update_min",
        sum(float(history["event_"+k+"1000"]["maintenance_ms"]) for k in ["density","fifo","diverse"])*updates/60000,
        histories=n, basis="repacking and selection only")
    cards = n*10*4
    add("planning", "double_read", "reader_hours", cards*2*1.5/60, cards*2/60, cards*4/60, n,
        "10 questions times four systems, 1 to 2 minutes per reader per card assumed")
with (R/"scaling.csv").open("w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
print(len(out), "rows")
