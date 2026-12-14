"""Post-evaluation diagnostics on frozen methods only. Does not prepare inputs."""
import json
from collections import Counter
from board import report
from evaluate import evaluate
from jobs import get
from panels import catalog


def summarize(panel):
    # Run after the reader, judge and method freeze. Never route by category.
    selection=get("selection.json")["selected"]
    names={"locomo":"wide","longmemeval":"focus"}
    if selection!=names:
        raise ValueError("Use this study's frozen configuration")
    base="a_0" if panel=="dev" else "reserved_raw_0"
    opts={s:("" if panel=="dev" else "reserved_")+v+"_0" for s,v in names.items()}
    report("g",panel,[base,*opts.values()])
    tags={r["qid"]:str(r["question_type"]) for r,f in catalog()}
    controls=evaluate("g",base,panel,panel+"_targets")
    out={}
    for suite,tag in opts.items():
        rows=[r for r in get(panel+"_targets.json") if r["benchmark"]==suite]
        values={}
        grades=evaluate("g",tag,panel,panel+"_targets")[suite]
        for q,(a,sa),(b,sb) in zip(rows,grades,controls[suite],strict=True):
            v=values.setdefault(tags[q["qid"]],Counter())
            v.update(n=1,raw=int(b or 0),candidate=int(a or 0),
                     failed_raw=int(sb!="ok"),failed_candidate=int(sa!="ok"))
            if sa==sb=="ok":
                v.update(fixes=int(a>b),losses=int(b>a))
        out[suite]=values
    return out


if __name__=="__main__":
    print(json.dumps({p:summarize(p) for p in ("dev","reserved")},indent=2))
