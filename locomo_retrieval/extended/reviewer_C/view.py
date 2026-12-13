"""Read a complete blinded packet section without repeating its dates and speaker names."""
import re
import sys
import shlex
from pathlib import Path

here = Path(__file__).resolve().parent
with (here/"commands.txt").open("a") as f:
    print("python3", shlex.join(sys.argv), file=f)
n, mode = sys.argv[1:3]
assert n in {"47","48","44"}
base = here.parent/("conv-"+n)
if mode == "build":
    results = []
    for key in "ABCDEF":
        hits = {}
        for word in (here/f"{n}{key}.txt").read_text().split():
            fact, evidence = word.split(":")
            i = int(fact)
            if i in hits:raise ValueError(word)
            hits[i] = evidence
        results.append(" ".join([key]+[f"{i}:{hits[i]}" for i in sorted(hits)]))
    (base/"labels.txt").write_text("\n".join(results)+"\n")
elif mode == "show":
    facts = (base/"facts.txt").read_text().splitlines()
    assert sys.argv[3] in list("ABCDEF")
    key=sys.argv[3]
    records=(base/(key+".txt")).read_text().splitlines()
    for pair in (here/f"{n}{key}.txt").read_text().split():
        q, evid=pair.split(":")
        print(facts[int(q)-1])
        for ix in set(map(int,re.findall(r"\d+",evid))):
            print(" ",records[ix-1])
else:
    assert mode in list("ABCDEF")+["facts"]
    rows=(base/(mode+".txt")).read_text().splitlines()
    start=int(sys.argv[3]) if len(sys.argv)>3 else 1
    end=int(sys.argv[4]) if len(sys.argv)>4 else len(rows)
    prev=""
    names={}
    for i,line in enumerate(rows,1):
        if i<start or i>end: continue
        j,text=line.split(" ",1)
        assert int(j)==i
        if mode!="facts":
            m=re.match(r"(\d{1,2} [A-Za-z]+,? 20\d\d):? (.*)",text)
            if m:
                day,text=m.groups()
                if day!=prev:
                    print("[report]",day)
                    prev=day
            if "| " in text and len(text.split("| ")[0])<15:
                speaker,text=text.split("| ",1)
                if speaker not in names:
                    names[speaker]=chr(ord("X")+len(names))
                    print("[speaker]",names[speaker],"=",speaker)
                text=names[speaker]+" "+text
        print(j,text)
