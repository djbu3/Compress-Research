"""Predeclared two-stage screening and replication on development only."""
import argparse
import json
from pathlib import Path
from board import report
from jobs import sha

# This order only breaks equal scores. Use the original direct controls first.
ARMS={
    "raw":"a", "linked":"b", "ranked":"c", "order":"order",
    "time":"time", "focus":"focus", "format":"format", "prompt":"prompt",
    "wide":"wide", "calendar":"calendar", "witness":"witness",
    "frame":"frame", "register":"register", "ledger":"ledger",
    "brief":"dev_brief_linked", "ground":"dev_ground_linked",
}
SUITES=("locomo","longmemeval")


def complete(arm):
    return all(x["complete"] and x["n"]==30 and x["status"]=={"ok":30} for x in arm.values())


def screen(first):
    if set(first)!=set(v+"_0" for v in ARMS.values()):
        raise ValueError("All development arms required")
    candidates=[k for k,v in ARMS.items() if complete(first[v+"_0"])]
    return {suite:max(candidates,key=lambda k:first[ARMS[k]+"_0"][suite]["correct"])
            for suite in SUITES}


def freeze(first,second):
    nominations=screen(first)
    names=[k for k in ARMS if k in {*nominations.values(),"raw","linked"}]
    if set(second)!=set(ARMS[k]+"_1" for k in names):
        raise ValueError("Missing or extraneous repeats")
    valid=[k for k in names if complete(second[ARMS[k]+"_1"])]
    chosen={}
    for suite in SUITES:
        def score(k):
            x=first[ARMS[k]+"_0"][suite]["correct"]
            y=second[ARMS[k]+"_1"][suite]["correct"]
            return x+y,min(x,y)
        chosen[suite]=max(valid,key=score)
    return dict(nominations=nominations,selected=chosen)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--freeze",action="store_true")
    args=p.parse_args()
    first=report("g","dev",[tag+"_0" for tag in ARMS.values()])
    Path("screen.json").write_text(json.dumps(first,indent=2)+"\n")
    print("nominations",screen(first))
    if args.freeze:
        names={"raw","linked",*screen(first).values()}
        second=report("g","dev",[v+"_1" for k,v in ARMS.items() if k in names])
        Path("repeat_panel.json").write_text(json.dumps(second,indent=2)+"\n")
        record=freeze(first,second)
        record["inputs"]={k:sha(Path(k).read_text()) for k in ("screen.json","repeat_panel.json")}
        with Path("selection.json").open("x") as f:
            json.dump(record,f,indent=2)
            f.write("\n")
        print(record)
