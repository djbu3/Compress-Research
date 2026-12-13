from pathlib import Path
import json,random
from construct import triple
from common import dump
panel=[]
for folder,c in [('pilot','conv-41'),('dev','conv-26'),('dev','conv-30')]:
    for k in range(1,4):
        src=Path(folder)/c/'JS_B'/f'{k:03}.json'
        if not src.exists():raise SystemExit('waiting for '+str(src))
        data=json.loads(src.read_text())
        if 'pool' not in data:continue
        for i,item in data['pool'].items():
            if not item['stage']:continue
            panel.append(((c,k,i),triple(data['facts'],item)))
random.Random(176).shuffle(panel)
dump('expert/key.json',{str(k):a for k,(a,b) in enumerate(panel)})
dump('expert/cases.json',{str(k):b for k,(a,b) in enumerate(panel)})
print(len(panel))
