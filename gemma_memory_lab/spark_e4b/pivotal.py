"""A controlled test of information loss. The same ambiguity needs opposite decisions by task."""
import random
from dataclasses import replace
from exchange import PEOPLE,World
from jobs import submit

SEED=980472
SYSTEM="""These reports of pin trades are dated, but may be out of order. At the beginning of June each guest had a pin bearing their own first name. A trade exchanges the pins being held at that moment. No trades outside these reports occurred. If a report explicitly says a trade is uncertain, consider both possibilities. If the answer differs between them, reply UNKNOWN. Otherwise give exactly one first name without punctuation."""
GAP="may or may not have traded pins."
NO="did not trade pins."
YES="traded pins."
KINDS=("ordinary","swapped","direct_gap","remote_gap","direct_no","remote_no")


def world(rng,i):
    names=tuple(rng.sample(PEOPLE,6))
    while True:
        rounds=[]
        for _ in range(4 if i%2==0 else 9):
            team=rng.sample(names,len(names))
            rounds.append(tuple(zip(team[::2],team[1::2],strict=True)))
        w=World(names,tuple(rounds),names[0])
        e=replace(w,rounds=w.rounds[:-1]).truth()["previous"]
        # A removed penultimate trade changes the target's previous partner.
        if len({w.person,*w.truth().values()})==4 and e!=w.truth()["previous"]:
            return w


def outcomes(w):
    actual=w.truth()
    out={"ordinary":actual,"swapped":actual}
    for tag,member in (("direct",w.person),("remote",actual["recent"])):
        alternate=tuple(p for p in w.rounds[-2] if member not in p)
        cf=replace(w,rounds=w.rounds[:-2]+(alternate,w.rounds[-1]))
        out[tag+"_no"]=cf.truth()
        out[tag+"_gap"]={k:v if v==cf.truth()[k] else "UNKNOWN" for k,v in actual.items()}
    assert out["direct_gap"]["previous"]==out["remote_gap"]["state"]=="UNKNOWN"
    assert out["remote_gap"]["previous"]==actual["previous"] and out["direct_gap"]["state"]==actual["state"]
    return out


def completions(lines):
    assert sum(line.count(GAP) for line in lines)==1
    return [[line.replace(GAP,phrase) for line in lines] for phrase in (YES,NO)]


def variants(w):
    base=w.views()["chrono"]
    versions={"ordinary":base,"swapped":base[:-2]+[base[-1],base[-2]]}
    # Generate paired interventions, exposing only a single ambiguous sentence to the reader.
    for tag,member in (("direct",w.person),("remote",w.truth()["recent"])):
        x,y=next(pair for pair in w.rounds[-2] if member in pair)
        line=base[-2].replace(f"{x} and {y} "+YES,f"{x} and {y} "+GAP)
        missing=base[:-2]+[line,base[-1]]
        yes,no=completions(missing)
        assert yes==base
        versions[tag+"_gap"]=missing
        versions[tag+"_no"]=no
    return versions


def plan(n=48):
    rng=random.Random(SEED)
    worlds=[]
    seq=[]
    for i in range(n):
        w=world(rng,i)
        worlds.append(w)
        for k,lines in variants(w).items():
            for t,q in w.questions().items():
                seq.append((i,t,k,[SYSTEM,"\n".join(lines)+"\n"+q]))
    random.Random(SEED+1).shuffle(seq)
    assert len(set(tuple(x) for i,t,k,x in seq))==len(seq)==n*18
    return worlds,seq


if __name__=="__main__":
    submit("g","pivotal",[p for i,t,k,p in plan()[1]])
