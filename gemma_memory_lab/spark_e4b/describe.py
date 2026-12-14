"""Render complete, failure-aware comparisons from aggregate files."""
from pathlib import Path
import json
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
    return DISPLAY.get(name,name)


def cell(row):
    n=row["n"]
    delta=f"+{row['fixes']} / −{row['regressions']}"
    failed=n-row["status"].get("ok",0)
    return f"{row['correct']}/{n} | {delta} | {failed}"


def table(title,results):
    lines=["## "+title,"",
        "| Arm | LoCoMo | Fix / loss | Failed | LongMemEval-S | Fix / loss | Failed |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for tag,r in results.items():
        lines.append("| "+pretty(tag)+" | "+cell(r["locomo"])+" | "+cell(r["longmemeval"])+" |")
    return "\n".join(lines)


if __name__=="__main__":
    parts=["# Paired answer leaderboard",
        "Every comparison uses the first row of its table as the control. Failures score zero in the full denominator. Fixes and losses refer only to complete pairs. All scores are independent binary judgements under the same protocol. The linked JSON files include intervals and valid pair counts. Repeats cover the same questions."]
    for title,name in [("All E4B · development","screen"),
                       ("All E4B · matched repeat","repeat_panel"),
                       ("All E4B · reserved","confirmation"),
                       ("Fixed Qwen reader · development","fixed_dev"),
                       ("Fixed Qwen reader · reserved","fixed_reserved")]:
        file=Path(name+".json")
        if file.exists():
            parts.append(table(title,get(file))+"\n\n[Paired aggregates]("+file.name+")")
    print("\n\n".join(parts))
