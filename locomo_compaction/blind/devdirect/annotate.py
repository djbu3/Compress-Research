"""Manual retention decisions by anonymous state. Evidence points to line order in show_union."""
from pathlib import Path
import json
from collections import Counter
base=Path(__file__).resolve().parent
def load(c):
    global states,labels,lines,path
    path=base/f'labels/retention-{c}.json'
    states=json.loads((base/f'public/conv-{c}/states.json').read_text())
    labels={'states':{},'spans':{}}
    lines=list(dict.fromkeys(line for r in sorted(states.values(),key=lambda r:len(r['memory']),reverse=True) for line in r['memory'].splitlines()))
def mark(s,yes,part=(),contradict=()):
    sid=f's{s:02}'
    record=states[sid]
    current=record['memory'].splitlines()
    codes=['A']*record['n']; refs=[]
    for category,keys in [('E',yes),('P',part),('C',contradict)]:
        for fid in sorted(keys):
            assert codes[fid-1]=='A'
            codes[fid-1]=category
            if category=='E':
                refs.append('+'.join(str(current.index(lines[int(k)-1])+1) for k in str(yes[fid]).split('+')))
    labels['states'][sid]=''.join(codes)
    labels['spans'][sid]=refs
def save():
    assert set(labels['states'])==set(states)
    with path.open('x') as f:json.dump(labels,f,indent=1)
    print(path,Counter(''.join(labels['states'].values())))
load(26)
a={1:14,3:50,4:30,6:33,12:68,13:95,14:94}
b=[2,5,7,8,9,10,11]
mark(1,a,b)
mark(2,{},[1,3,6,9,10,12,13,14])
mark(3,{**a,16:107,17:109},b+[18])
mark(4,{1:135,3:137,17:131},[2,5,6,10,12,13,14,16])
mark(5,{17:172},[1,3,6,9,10,12,13,14,16,18])
mark(6,{5:168},[1,2,3,6,10,12,13,14,16,17])
save()
load(30)
a={2:'10+11',4:59,5:66,6:73,7:121,8:127,9:151,10:186,11:180,12:171,13:242,14:244,15:248}
mark(1,{18:358},[1,2,3,4,5,6,7,8,9,14,16,17])
mark(2,{1:312,2:314,18:322},[3,5,6,9,14,17])
mark(3,{4:339},[1,2,3,5,6,7,8,9,14])
mark(4,a,[3])
mark(5,{18:290},[1,2,3,5,6,9,12,13,14,15,16,17])
mark(6,{},[1,2,3,5,6,9,10,12,13,14,15])
mark(7,{**a,16:279,17:280,18:283},[3])
save()
