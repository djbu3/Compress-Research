"""A shared archive, three operations with the same single-name response space."""
from dataclasses import dataclass
import random
from jobs import submit

SEED=236125
PEOPLE="Tara Bella Max Ivan Lori Eric Joel Kate Vera Ben Rose Luke Sara Mara Alex Owen".split()
SYSTEM="""These are dated reports, possibly out of order. At the beginning of June each guest had their own pin bearing their own first name. A trade exchanges the two pins held at that moment. Only the reported trades took place. Use dates to order the trades. Give exactly one first name, without punctuation. If the reports are insufficient, reply UNKNOWN."""
ORDER=("chrono","first","last","only")


@dataclass(frozen=True)
class World:
    names:tuple
    rounds:tuple
    person:str

    def truth(self):
        hand={p:p for p in self.names}
        history=[]
        for rnd in self.rounds:
            for a,b in rnd:
                hand[a],hand[b]=hand[b],hand[a]
                if self.person in (a,b):
                    history.append(a if b==self.person else b)
        return dict(recent=history[-1],previous=history[-2],state=hand[self.person])

    def questions(self):
        who=self.person
        return dict(recent=f"Who traded pins with {who} most recently in June?",
            previous=f"Who traded pins with {who} immediately before {who}'s most recent trade in June?",
            state=f"Whose name is on the pin that {who} holds after all the June trades?")

    def views(self):
        logs=[f"June {day}. "+ " ".join(f"{a} and {b} traded pins." for a,b in rnd)
              for day,rnd in enumerate(self.rounds,1)]
        front=[logs[-1],*logs[:-1]]
        return dict(chrono=logs,first=front,last=front[::-1],only=front[:1])


def plan(n=64):
    rng=random.Random(SEED)
    cases=[]
    seq=[]
    for i in range(n):
        depth=(4,9)[i%2]
        names=tuple(rng.sample(PEOPLE,6))
        while True:
            rounds=[]
            for _ in range(depth):
                team=rng.sample(names,len(names))
                rounds.append(tuple(zip(team[::2],team[1::2],strict=True)))
            w=World(names,tuple(rounds),names[0])
            if len({*w.truth().values(),w.person})==4:
                break
        cases.append(w)
        for task,q in w.questions().items():
            for k,lines in w.views().items():
                seq.append((i,task,k,[SYSTEM,"\n".join(lines)+"\n"+q]))
    random.Random(SEED+1).shuffle(seq)
    assert len({tuple(p) for i,t,k,p in seq})==len(seq)
    return cases,seq


if __name__=="__main__":
    submit("g","exchange",[p for i,t,k,p in plan()[1]])
