"""Compare the working data tree and/or independently regenerated occurrence rows."""
import argparse
import csv
import json
from pathlib import Path
from snapshot import LAB, ARCH, digest, files


def compare_live(raw, records):
    expected = {(k,p):(int(n),h) for k,p,n,h,*_ in records if k=="raw" or
                (k=="lab" and p.split("/")[0] in ("runs","banks","data"))}
    found={}
    for name in ("runs","banks","data"):
        for p in files(LAB/name):
            found["lab",str(p.relative_to(LAB))]=(p.stat().st_size,digest(p))
    for k,p in expected:
        if k=="raw":
            found[k,p]=((raw/p).stat().st_size,digest(raw/p))
    assert found==expected
    print("Live inputs, banks and run files matched",len(found))


def compare_rows(out, restored):
    folder=restored/"lab/runs/access-20261214"
    n=0
    total=0
    for original in folder.glob("*.json"):
        record=json.loads(original.read_text())
        if not isinstance(record,dict) or "rows" not in record:
            continue
        dataset,tag=original.name.split("-",1)
        path=out/dataset/("rerank.json" if tag=="final.json" else tag)
        assert json.loads(path.read_text())["rows"]==record["rows"]
        n+=1
        total+=len(record["rows"])
    assert (n,total)==(15,6296)
    print("Occurrence records matched",n,total)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    p=argparse.ArgumentParser()
    p.add_argument("--live-raw",type=Path)
    p.add_argument("--regenerated",type=Path)
    p.add_argument("--private",type=Path)
    args=p.parse_args()
    if args.live_raw:
        with (ARCH/"ARTIFACT_MANIFEST.csv").open() as f:
            compare_live(args.live_raw,list(csv.reader(f))[1:])
    if args.regenerated and args.private:
        compare_rows(args.regenerated,args.private)
