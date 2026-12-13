"""Record reviewed decisions. Integer and plus-delimited line citations mark positive targets."""
import json
from pathlib import Path

def save(c,states):
    root=Path("blind/eval")
    name="conv-"+str(c)
    p=root/"labels"/(name+".json")
    data=json.loads(p.read_text())
    ref=json.loads((root/"public"/name/"states.json").read_text())
    assert len(states)==len(ref)
    assert all(v=="" for v in data["states"].values()),"do not overwrite recorded labels"
    for i,verdicts in enumerate(states,1):
        k=f"s{i:02d}"
        x=verdicts.split()
        assert len(x)==ref[k]["n"], (k,len(x),ref[k]["n"])
        data["states"][k]="".join("E" if v[0].isdigit() else v for v in x)
        data["spans"][k]=[int(v) if v.isdecimal() else v for v in x if v[0].isdigit()]
        for j,v in enumerate(x):
            if v[0].isdigit():
                for t in v.split("+"):
                    assert 0<int(t)<=len(ref[k]["memory"].splitlines())
        print(name,k,data["states"][k],data["spans"][k])
    p.write_text(json.dumps(data,indent=1)+"\n")

if __name__=="__main__":
    save(49,[
        "53 62 55+56 P A 113   169 172 P 230 239+242 245   318 319+320+321 303+304+305",
        "16 17 P 48 51 45   71 72+73+74 P 101 P 100   A P P 151 154 155",
        "19 20+21 P P A P   A A P A A A   A P P A P A",
        "16 17 P 48 51 45   71 72+73+74 P 101 P 100   A P P",
        "P P P P P 1   A A P P 2 2   A P P A P A",
        "20 P P P A P   A A P A A A   A P P A P A",
        "53 62 55+56 P A 113   169 172 P 230 239+242 245   318 319+320+321 303+304+305 P 392 P",
    ])
