"""Recheck the input hash and endpoint receipt before scoring exploratory Luna runs."""
from collections import defaultdict,Counter
import json
from board import identity
from jobs import get,result,sha
from luna import suite,run_path,MODEL
from mechanism import generate,number
from mechanism_score import kind,interval


def answers(name):
    outputs=[]
    for i,prompt in enumerate(suite(name)):
        file=run_path(name)/(str(i)+".json")
        if not file.exists():
            outputs.append({"status":"missing"})
            continue
        r=get(file)
        assert r["input_sha"]==sha(json.dumps(prompt))
        if r["status"]=="ok":
            assert r["model"]==MODEL and r["provider"]=="OpenAI"
        outputs.append(r)
    return outputs


def fingerprint(cases,rows):
    groups=defaultdict(Counter)
    byblock=defaultdict(list)
    for c,r in zip(cases,rows,strict=True):
        k=kind(c,number(r))
        for label in ("all",c.task+"/"+c.overlap,c.task+"/"+c.overlap+"/"+c.layout):
            groups[label].update(n=1)
            groups[label][k]+=1
        sign=(1 if c.overlap=="far" else -1)*(1 if c.task=="balance" else -1)
        byblock[c.block].append(4*sign*int(k=="correct"))
    return dict(worker=Counter(r["status"] for r in rows),groups=groups,
                excess=interval([sum(x)/len(x) for _,x in sorted(byblock.items())]))


if __name__=="__main__":
    all_cases=generate()
    inputs=suite("twin")
    lookup={tuple(x):i for i,x in enumerate(inputs)}
    cases=[c for c in all_cases if c.messages in lookup]
    assert [list(c.messages) for c in cases]==inputs
    report={"model":MODEL,"provider":"OpenAI","luna":fingerprint(cases,answers("twin"))}
    for role in ("g","r"):
        identity(role,"mechanism")
        prompts=get(role+"/mechanism.job")["inputs"]
        results={tuple(p):r for p,r in zip(prompts,result(role,"mechanism"),strict=True)}
        report[role]=fingerprint(cases,[results[c.messages] for c in cases])
    print(json.dumps(report,indent=2))
