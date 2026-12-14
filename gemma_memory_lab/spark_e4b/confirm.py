"""Prepare preregistered transfer jobs from the immutable selection."""
import json
from pathlib import Path
from arms import run
from jobs import get,sha
from panels import build,HERE
from select_method import freeze,ARMS


def main():
    record=get("selection.json")
    for k,h in record["inputs"].items():
        assert sha(Path(k).read_text())==h
    decision=freeze(get("screen.json"),get("repeat_panel.json"))
    assert record["selected"]==decision["selected"]
    methods=[k for k in ARMS if k in {"raw","linked",*decision["selected"].values()}]
    ids=get(HERE/"reserved_ids.json")
    assert len(ids)==120 and not set(ids).intersection(get(HERE/"dev_ids.json"))
    build(ids,"reserved",[m for m in methods if m not in ("brief","ground")],0)
    run("g","linked","reserved_distill_linked",0,"distill","reserved")
    for arm in ("raw","linked"):
        run("r",arm,"reserved_direct_"+arm,0,"direct","reserved")
    with Path("confirm_list.json").open("x") as f:
        json.dump(methods,f,indent=2)
        f.write("\n")


if __name__=="__main__":
    main()
