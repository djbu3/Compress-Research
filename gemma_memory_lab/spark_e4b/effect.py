"""Offline matched factorial contrasts on identical linked source occurrences."""
import argparse
import json
from board import report
from evaluate import evaluate
from jobs import get


def contrasts():
    tags=["b_0","prompt_0","format_0","time_0","focus_0","calendar_0","wide_0","witness_0",
          "dev_brief_linked_0","dev_ground_linked_0","ledger_0","frame_0","register_0"]
    report("g","dev",tags)
    pairs=[("prompt_0","b_0"),("format_0","b_0"),("time_0","format_0"),("time_0","prompt_0"),
           ("focus_0","time_0"),("calendar_0","focus_0"),("wide_0","time_0"),
           ("dev_brief_linked_0","b_0"),("dev_ground_linked_0","dev_brief_linked_0"),
           ("ledger_0","frame_0"),("register_0","frame_0")]
    out={}
    for candidate,base in pairs:
        info=report("g","dev",[base,candidate])[candidate]
        out[candidate+" vs "+base]={s:{k:x[k] for k in
            ("fixes","regressions","paired_n","delta_pp","ci95_pp")} for s,x in info.items()}
    # Within-item difference-in-differences on the complete factorial.
    cells=[evaluate("g",tag,"dev","dev_targets") for tag in tags[:4]]
    out["interaction"]={}
    for bench in cells[0]:
        values=[z[0]-y[0]-x[0]+w[0] for w,x,y,z in zip(*(c[bench] for c in cells),strict=True)
                if all(i[1]=="ok" for i in (w,x,y,z))]
        out["interaction"][bench]={"n":len(values),"sum":sum(values)}
    # Compare only the affected day questions as a separate secondary cut.
    a,b=[get("g/"+tag+"_0.job")["inputs"] for tag in ("focus","calendar")]
    mask=[x!=y for x,y in zip(a,b,strict=True)]
    def results(tag):
        data=evaluate("g",tag,"dev","dev_targets")
        sequences={k:iter(v) for k,v in data.items()}
        return [next(sequences[t["benchmark"]]) for t in get("dev_targets.json")]
    out["day_intervention"]={}
    for arm in ("focus_0","calendar_0"):
        group=[r for r,m in zip(results(arm),mask,strict=True) if m]
        out["day_intervention"][arm]={"n":len(group),"correct":sum(s or 0 for s,t in group),
                                     "failed":sum(t!="ok" for s,t in group)}
    return out


if __name__=="__main__":
    print(json.dumps(contrasts(),indent=2))
