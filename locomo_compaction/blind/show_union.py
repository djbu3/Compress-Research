"""Display all distinct lines and state presence masks without method labels."""
import json,sys,re
from collections import defaultdict
from pathlib import Path
p=Path(sys.argv[1])/'public'/('conv-'+sys.argv[2])/'states.json'
states=json.loads(p.read_text())
rows=defaultdict(dict)
for s,r in sorted(states.items(),key=lambda item:len(item[1]['memory']),reverse=True):
    for i,line in enumerate(r['memory'].splitlines(),1):rows[line][s]=i
print(list(states),len(rows))
for k,(line,m) in enumerate(rows.items(),1):
    if len(sys.argv)>3 and not re.search(sys.argv[3],line,re.I):continue
    print(k,''.join(str(int(x[1:])) if x in m else '-' for x in states),line)
