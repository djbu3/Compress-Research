"""Run under the private host account. Generate dependent jobs after completion."""
import argparse
from pathlib import Path
import time
from jobs import get
from evaluate import evaluate
from arms import run


def enqueue(role,tag):
    while not Path(role,tag+".result").exists():
        time.sleep(4)
    evaluate(role,tag,"reserved","reserved_targets",True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=["r","g"])
    role=p.parse_args().role
    if role=="r":
        for mode in ("direct_raw","direct_linked","brief_linked","ground_linked"):
            enqueue("r","reserved_"+mode+"_0")
        return
    methods=get("confirm_list.json")
    while not Path("g/reserved_distill_linked_0.result").exists():
        time.sleep(4)
    for mode in ("brief","ground"):
        run("r","linked","reserved_"+mode+"_linked",0,mode,"reserved")
        if mode in methods:
            run("g","linked","reserved_"+mode+"_linked",0,mode,"reserved")
    for method in methods:
        suffix="_linked" if method in ("brief","ground") else ""
        enqueue("g","reserved_"+method+suffix+"_0")


if __name__=="__main__":
    main()
