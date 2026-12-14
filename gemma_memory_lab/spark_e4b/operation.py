"""Factorial binary state updates, with both reader probes and direct questions."""
from dataclasses import dataclass
import random
from itertools import product
from jobs import submit

SEED=224734
RULE=("Only the listed activities happened. Each device has exactly two possible states. "
      "A toggle switches the device to the other state. Leaving it alone preserves its state. "
      "Reply only YES or NO.")
TASKS=("initial","action","state","alternate","opposite")


@dataclass(frozen=True)
class World:
    block:int
    split:str
    interference:str
    style:str
    first:int
    toggle:int
    prompts:dict


def generate(seed=SEED):
    rng=random.Random(seed)
    cases=[]
    seen=set()
    for block in range(40):
        old=block<16
        split="calibrate" if old else "test"
        busy=block%2
        style="notes" if (block//2)%2 else "prose"
        who,other=rng.sample(("Vera Lea Otto Lola Mei Ken Marc Lu Dora Seth Remy Jo" if old else
                              "Emil Raul Gail Mo Jill Dana Sam Imani Robin Suki Paul Beth").split(),2)
        token=rng.choice("red blue yellow green silver black gold pink lilac violet".split())
        noun,pos,neg=("locker","open","closed") if old else ("lamp","on","off")
        while (who,token) in seen:
            token=rng.choice("red blue yellow green silver black gold pink lilac violet".split())
        seen.add((who,token))
        target=f"{who}'s {token} {noun}"
        who2=f"{other}'s {token} {noun}"
        slot=rng.randrange(2)
        different=(block//4)%2
        for first,change in product((0,1),repeat=2):
            # The paired record disagrees on one input so its final state is always opposite.
            views=[(target,first,change)]
            if busy:
                views.append((who2,1-first if different else first,change if different else 1-change))
            if slot:
                views.reverse()
            events=[]
            for ref,s,a in views:
                status=pos if s else neg
                action="toggled" if a else "left alone"
                events.append(f"At the start, {ref} was {status}. Then it was {action}." if style=="prose"
                              else f"{ref} | starting state {status} | {action}")
            source="\n".join(events)
            questions={"initial":f"Was {target} {pos} at the start?",
                       "action":f"Was {target} toggled?",
                       "state":f"Was {target} {pos} at the end?",
                       "alternate":f"After all the recorded activities, was {target} {pos}?",
                       "opposite":f"Was {target} {neg} at the end?"}
            prompts={k:[RULE,source+"\n"+q] for k,q in questions.items()}
            cases.append(World(block,split,"paired" if busy else "single",style,first,change,prompts))
    return cases


def plan():
    worlds=generate()
    order=[(i,m) for i in range(len(worlds)) for m in TASKS]
    random.Random(SEED+1).shuffle(order)
    prompts=[worlds[i].prompts[m] for i,m in order]
    assert len({tuple(v) for v in prompts})==len(prompts)
    return worlds,order,prompts


def execute(initial,toggle):
    return None if None in (initial,toggle) else int(initial!=toggle)


if __name__=="__main__":
    for role in ("g","j"):
        submit(role,"operation",plan()[2])
