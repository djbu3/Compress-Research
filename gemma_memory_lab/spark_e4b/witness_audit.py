"""Eval-only evidence joins. No oracle selectors are sent to an inference worker."""
import argparse
from collections import Counter,defaultdict
import re
from pathlib import Path
import json
from jobs import get,result
from panels import catalog,assemble,advanced,wi,event,wall_time
from witnesses_count import material,compute
from gemma_memory_lab.diagnostics import labels,measure,_turn


def cases(root):
    ids={q["qid"]:(q,f) for q,f in catalog()}
    marks=labels("longmemeval",get(root/"longmemeval-s/longmemeval_s_cleaned.json"),None)
    _,_,traces=compute(True)
    for t,(_,rec,text),source,(v,p,lex) in zip(get("counts_targets.json")[19:],material(),
                      get("g/counts_original.job")["inputs"][19:],traces,strict=True):
        q,path=ids[t["qid"]]
        bank=get(path)
        view,order,groups=assemble(text,q["question_date"],bank)
        focus=wi.focus(view["arms"]["linked"],bank,text)
        assert source==advanced(view,order,groups,bank)["focus"]
        slots=defaultdict(list)
        for k in sorted(focus):
            slots[bank[k]["metadata"]["session"]].append(k)
        ordered=[k for d in sorted(slots.values(),key=lambda a:wall_time(bank[a[0]]["metadata"]["session_date"])) for k in d]
        assert len(rec)==len(ordered) and all(row.startswith(event(bank[k])) for k,row in zip(ordered,rec,strict=True))
        refs=marks[q["qid"]]
        m=measure(refs,"longmemeval",bank,{"focus":ordered})
        found={a for a,k in enumerate(ordered,1) if _turn(bank[k],"longmemeval") in refs}
        stage=m["status"]
        if stage=="eligible":
            stage="full" if m["required"]==len(found) else "partial"
        yield stage,t,found,v,p,lex


def run(root):
    out=defaultdict(Counter)
    for stage,t,marked,v,picked,lex in cases(root):
        d=out[stage]
        d.update(n=1,marked_in_view=len(marked),marked_picked=len(marked&picked),
                 marked_lexical=len(marked&lex),all_visible_marks_picked=int(marked<=picked),
                 extra_votes_positive=sum(n>0 for i,n in v.items() if i not in marked))
        if not re.fullmatch(r"\d+",str(t["gold"]).strip()):
            continue
        target=int(t["gold"])
        estimates={name:sum(v[i] for i in ix) for name,ix in
                   [("all",set(v)),("selected",picked),("lexical",lex),("offline_marks",marked)]}
        d.update(integer=1)
        for k,x in estimates.items():
            d[k+"_exact"]+=int(x==target)
            d[k+"_low"]+=int(x<target)
            d[k+"_high"]+=int(x>target)
        d.update(marked_complete_selection=int(marked<=picked),
            selected_wrong_with_marks=int(marked<=picked and estimates["selected"]!=target),
            marked_would_fix=int(estimates["offline_marks"]==target and estimates["selected"]!=target),
            marked_would_hurt=int(estimates["offline_marks"]!=target and estimates["selected"]==target))
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("raw",type=Path)
    print(json.dumps(run(p.parse_args().raw),indent=2))
