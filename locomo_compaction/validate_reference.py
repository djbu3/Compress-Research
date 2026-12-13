"""Cross-check the numerical appendix against djbu3/Compress and test audit closure."""
import json
from pathlib import Path
import sys
import scipy
import numpy
from reference.core import Candidate, Fact, CoverageState, CoverInfeasible, SerializationError, SerializationSpec, lp_duals, solve_cover, lazy_verify, record_jsonl, Label

print(sys.version, scipy.__version__, numpy.__version__)
scope = ("day1",)
states = json.loads(Path(__file__).with_name("toy_lp_validation.json").read_text())["states"]
assert len(states) == 18
for state in states:
    facts = [Fact(f, f, scope) for f in state["fact_ids"]]
    # The reference kernel accepts integer costs. Half-units keep 0.5 exact.
    candidates = [Candidate(c["id"], {"sessions":scope,"text":c["id"]}, int(2*c["illustrative_cost"]), "toy") for c in state["columns"]]
    edges = {(c["id"],f): Label.ENTAILED for c in state["columns"] for f in c["facts"]}
    graph = CoverageState(facts, candidates, "toy", edges)
    ip, lp = solve_cover(graph), lp_duals(graph)
    assert abs(ip.cost/2-state["mip"]) < 1e-7
    assert abs(lp.objective/2-state["lp"]) < 1e-7
    print(state["state"], lp.objective/2, ip.cost/2, ip.ids)

def length(text):
    return len(text.encode("utf8"))

def entry(name, text):
    obj={"text": text, "sessions":scope}
    return Candidate(name, obj, length(record_jsonl(obj)), "ctx")

fact = Fact("t","Ana did not go.",scope)
ok, bad = entry("ok","Ana did not go."), entry("bad","Ana went.")
spec=SerializationSpec({"date":"Monday"}, length, "bytes")
graph=CoverageState([fact],[ok,bad],"ctx",{("ok","t"):Label.ENTAILED})
ans=lazy_verify(graph,lambda pairs:{("bad","t"):Label.UNKNOWN},pair_budget=1,serialization=spec)
assert ans.solution.ids==("ok",) and ans.pair_checks==1 and ans.status=="partial"
assert spec.check([ok])>ok.cost
assert lazy_verify(graph,lambda _: {},pair_budget=1).pair_checks==0
try:
    solve_cover(CoverageState([fact],[bad],"ctx"))
except CoverInfeasible:
    print("PASS uncovered row rejected")
else:
    raise AssertionError("uncovered row accepted")
try:
    spec.check([Candidate("bad",bad.record,bad.cost-1,"ctx")])
except SerializationError:
    print("PASS understated cost rejected")
else:
    raise AssertionError("understated cost accepted")
print("PASS 18 cross-checks + unknown, retry, uncovered row, header and tampered-cost cases")
