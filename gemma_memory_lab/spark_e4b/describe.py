"""Render complete, failure-aware comparisons from aggregate files."""
from pathlib import Path
from jobs import get

DISPLAY={
    "a":"Raw", "b":"Linked", "c":"Same number by rank",
    "order":"Same number, session order", "format":"Timeline only",
    "prompt":"Instructions only", "time":"Timeline and instructions",
    "focus":"Perspective filter", "calendar":"Calendar distances",
    "wide":"Wider linked timeline", "witness":"Statement retrieval",
    "frame":"Question outside archive", "register":"Statement register",
    "ledger":"Speaker ledger", "direct_raw":"Raw", "direct_linked":"Linked",
    "brief_linked":"Gemma brief", "ground_linked":"Gemma brief with records",
    "raw":"Raw","linked":"Linked","ranked":"Same number by rank",
}


def pretty(tag):
    name=tag.removeprefix("dev_").removeprefix("reserved_").rsplit("_",1)[0]
    return DISPLAY.get(name,name) if tag.endswith(("_0","_1")) else DISPLAY.get(tag,tag)


def cell(row):
    n=row["n"]
    delta=f"+{row['fixes']} / −{row['regressions']}"
    failed=row["failed"] if "failed" in row else n-row["status"].get("ok",0)
    return f"{row['correct']}/{n} | {delta} | {failed}"


def table(title,results):
    lines=["## "+title,"",
        "| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for tag,r in results.items():
        def show(b):
            return cell(r[b]) if b in r else "— | — | —"
        lines.append("| "+pretty(tag)+" | "+show("locomo")+" | "+show("longmemeval")+" |")
    return "\n".join(lines)


if __name__=="__main__":
    parts=["# Paired answer leaderboard",
        "Every comparison uses the first row of its table as the control. Failures score zero in the full denominator. Fixes and losses refer only to complete pairs. LoCoMo and LongMemEval use the same independent binary judgement protocol. The external BEAM panel uses the separate frozen rubric protocol. The linked JSON files include intervals and valid pair counts. Repeats cover the same questions."]
    for title,name in [("All E4B · development","screen"),
                       ("All E4B · matched repeat","repeat_panel"),
                       ("All E4B · reserved","confirmation"),
                       ("Fixed Qwen reader · development","fixed_dev"),
                       ("Fixed Qwen reader · reserved","fixed_reserved")]:
        file=Path(name+".json")
        if file.exists():
            parts.append(table(title,get(file))+"\n\n[Paired aggregates]("+file.name+")")
    parts.append("The following panels test different question subsets. Some share histories or examples. Dashes indicate a benchmark outside that test. A failed slot contributes zero and disqualifies a comparison from selection. Each selection panel uses the same chronological baseline and test questions as the preceding session-order panel. In natural use, recall and apply see the same evidence. Empty arms see only the question and date. The wording rule uses apply on cue questions and recall on controls. Post-answer heads see only the question and one response at a time. The layer and geometry forecasts see the original prompts. CE uses binary cross-entropy and rank uses pairwise training. The short policy picks the shorter proposed answer.")
    for name,title in [("sets_first","LoCoMo enumeration"),("sets_repeat","LoCoMo enumeration repeat")]:
        if Path(name+".json").exists():
            parts.append(table(title,get(name+".json"))+"\n\n[Paired aggregates]("+name+".json)")
    for name,title,control in [
          ("natural_ops","State and elapsed time · Gemma","base"),
          ("counts_g","Quantities · Gemma",None),
          ("counts_r","Quantities · fixed Qwen",None),
          ("review","Generated inventories · Gemma","original"),
          ("natural_units","Contributions per proposal · Gemma","direct"),
          ("natural_extra","New units · Gemma","direct"),
          ("natural_witness","Numbered turns · strict parser","direct"),
          ("natural_session","Numbered turns · zero accepted","direct"),
          ("natural_heads","Binary verification · controls are the original YES and NO logits","base")]:
        if not Path(name+".json").exists():
            continue
        data=get(name+".json")
        entries={}
        for b in ["locomo","longmemeval"]:
            for tag,v in data.get(b,{}).items():
                if control and not tag.endswith(" vs "+control):
                    continue
                label=tag.split(" vs ")[0]
                entries.setdefault(label,{})[b]=v
        if control:
            entries={control:entries[control],**entries}
        parts.append(table(title,entries)+"\n\n[Paired aggregates]("+name+".json)")
    for suffix,title in (("scores","primary"),("repeat","majority sensitivity")):
        scores="transport_"+suffix+".json"
        readout="readout_"+suffix+".json"
        if not Path(scores).exists():
            continue
        d=get(scores)
        for split in (("fit","test") if suffix=="scores" else ("test",)):
            entries={}
            for b in ("locomo","longmemeval"):
                for k,v in d[b][split]["answers"].items():
                    entries.setdefault(k,{})[b]=v
            parts.append(table("Non-counting session order · "+split+" · "+title,entries)+
                "\n\n[Paired aggregates]("+scores+")")
        if Path(readout).exists():
            entries={"chrono":entries["chrono"]}
            learned=get(readout)
            for b in ("locomo","longmemeval"):
                for k,v in learned[b]["methods"].items():
                    entries.setdefault(k,{})[b]=v
            parts.append(table("Selecting among the same four answers · test · "+title,entries)+
                  "\n\n[Paired aggregates]("+readout+")")
    for suffix,title in (("scores","primary"),("repeat","majority sensitivity")):
        source="intent_"+suffix+".json"
        if not Path(source).exists():
            continue
        data=get(source)
        for split in ("all","cue","control"):
            entries={}
            for b in ("locomo","longmemeval"):
                for k,v in data[b][split]["answers"].items():
                    entries.setdefault(k,{})[b]=v
            parts.append(table("Natural use of memory · "+split+" · "+title,entries)+
                   "\n\n[Paired aggregates]("+source+")")
        forecast="latent_"+("natural" if suffix=="scores" else "repeat")+".json"
        if Path(forecast).exists():
            other=get(forecast)
            entries={}
            for b in ("locomo","longmemeval"):
                for k in ("recall","apply","rule","ce"):
                    entries.setdefault(k,{})[b]=data[b]["all"]["answers"][k]
                for k in ("confidence","margin","entropy","geometry","layer30"):
                    entries.setdefault(k,{})[b]=other[b]["selection"][k]["vs_recall"]
            parts.append(table("Choosing the instruction from the prompt · "+title,entries)+
                   "\n\n[Paired aggregates]("+forecast+"). CE uses the generated answers. The last five rows use only the prompts.")
        control="context_scores.json"
        if Path(control).exists():
            other=get(control)["primary" if suffix=="scores" else "majority"]
            original=get("transport_"+suffix+".json")
            entries={}
            for b in ("locomo","longmemeval"):
                for k in ("chrono","only"):
                    entries.setdefault(k,{})[b]=original[b]["test"]["answers"][k]
                for k,v in other[b]["restriction"]["policies"].items():
                    if k!="pooled":
                        entries.setdefault(k,{})[b]=v["vs_original"]
            parts.append(table("Choosing full or single-session records · "+title,entries)+
                         "\n\n[Paired aggregates]("+control+")")
    if Path("external_scores.json").exists():
        external=get("external_scores.json")
        parts.append("## BEAM 100K · eight new histories · separate criterion-based outcome\n\n"
          "All criteria must receive full credit. The mean first averages criteria within a question. "
          "Invalid items contribute zero to both rates. Each table compares against recall. "
          "The alternative input for the no-record forecast is blank, while its answer choices use records. "
          "Regrading uses a two-of-three vote per criterion, with split or invalid votes retained in the "
          "[paired report](external_scores.json).")
        for key,title in (("primary","Initial grades"),("majority","Majority sensitivity")):
            z=external[key]["answers"]
            lines=["### "+title,"","| Policy | Strict | Fix / loss | Pairs | Failed | Mean credit |",
                   "|---|---:|---:|---:|---:|---:|"]
            for k in ("recall","apply","rule","confidence","margin","entropy","geometry","no_records","layer30"):
                row=z[k]["vs_recall"]
                mean=z[k]["partial_vs_recall"]["mean"]
                lines.append(f"| {k} | {row['correct']}/{row['n']} | +{row['fixes']} / −{row['regressions']} | "
                             f"{row['paired_n']} | {row['failed']} | {mean:.3f} |")
            parts.append("\n".join(lines))
    if all(Path(f).exists() for f in ("contrast_heads.json","external_scores.json","intent_scores.json","intent_repeat.json")):
        d=get("contrast_heads.json")
        parts.append("## Retrospective training on instruction differences\n\n"
              "The first row is the recall baseline. Each training set excludes the evaluation benchmark. "
              "The constant choice is fixed application on these fits. BEAM uses full criterion credit and the other "
              "benchmarks use binary matching. These are existing answers, with no second holdout claim. "
              "See the [fits, errors and compared pairs](contrast_heads.json).")
        for name,label in (("primary","Initial grades"),("majority","Majority sensitivity")):
            lines=["### "+label,"","| Test | Policy | Strict | Fix / loss | Pairs | Failed |",
                   "|---|---|---:|---:|---:|---:|"]
            for b,title in (("locomo","LoCoMo"),("longmemeval","LongMemEval-S"),("beam","BEAM 100K")):
                rows=d[b][name]["methods"]
                baseline=(external[name]["answers"]["recall"]["vs_recall"] if b=="beam" else
                          get("intent_"+("scores" if name=="primary" else "repeat")+".json")[b]["all"]["answers"]["recall"])
                for key,r in {"recall":baseline,**{k:v["vs_recall"] for k,v in rows.items()}}.items():
                    lines.append(f"| {title} | {key} | {r['correct']}/{r['n']} | +{r['fixes']} / −{r['regressions']} | "
                                 f"{r['paired_n']} | {r['failed']} |")
            parts.append("\n".join(lines))
    print("\n\n".join(parts))
