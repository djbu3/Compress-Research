from lib9 import *
import random
# Both prompts and writer schedules, method hidden. Include original outputs for reliability.
s=sorted(set((z['id'],z['gold'],z['prediction']) for z in rows('results/replay_cases.csv')))
random.Random(887).shuffle(s)
table('natural/replicate_blind.csv',[dict(code=i,id=j,target=t,prediction=x) for i,(j,t,x) in enumerate(s)])
print(len(s))
