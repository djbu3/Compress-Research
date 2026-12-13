from lib9 import *
import random
d=defaultdict(set)
for z in rows('results/text.csv'):d[z['id']].add(z['prediction'])
perm=[(i,x) for i in sorted(d) for x in sorted(d[i])]
random.Random(79).shuffle(perm)
a=read('natural/locked.json')
table('natural/blind_values.csv',[dict(code=j,id=i,target=a[i]['target'],prediction=x) for j,(i,x) in enumerate(perm)])
print(len(perm))
