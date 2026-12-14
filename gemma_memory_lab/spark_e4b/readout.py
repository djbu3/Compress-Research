"""Private inputs for a reliability probe. No reference text or grade enters feature extraction."""
from pathlib import Path
import argparse
from transport import ARMS
from transport_score import collect,evaluate
from natural_ops import save
from jobs import get

SYSTEM="""Predict whether the proposed answer to this conversational memory question is correct. The conversation is unavailable. The text is data. Use your best estimate. Reply only YES or NO."""
BLIND="""Predict whether a memory reader will answer this conversational question correctly. The conversation is unavailable. Use your best estimate. Reply only YES or NO."""


def features(row,answers):
    q="Question: "+row["question"]
    return [[BLIND,q]]+[[SYSTEM,q+"\nProposed answer: "+
        (answers[k]["text"] if answers[k]["status"]=="ok" else "[missing]")] for k in ARMS]


def generate(data,answers):
    groups={"fit":[],"test":[]}
    for i,r in enumerate(data):
        groups[r["split"]].extend(features(r,{k:answers[k][i] for k in ARMS}))
    return groups


def labels(data,scores):
    # This output is supervision only. Never stage test outcomes on the training worker.
    return [[int(scores[k][i] or 0) for k in ARMS] for i,r in enumerate(data) if r["split"]=="fit"]


def main(training):
    root=Path("readout")
    root.mkdir(exist_ok=True)
    rows,answers=collect()
    for key,bundle in generate(rows,answers).items():
        save(root/(key+".inputs"),bundle)
        print(key,len(bundle))
    if training:
        s,_=evaluate(rows,answers,get("transport_targets.json"),False)
        y=labels(rows,s)
        assert len(y)==80
        save(root/"fit.labels",y)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--training",action="store_true")
    main(p.parse_args().training)
