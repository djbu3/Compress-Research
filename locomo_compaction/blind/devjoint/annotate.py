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
a={1:'42+43',2:37,3:50,4:85,5:81,6:89,7:149,9:'145+146+147',12:199,13:'271+272',14:266}
b=[8,10,11,15]
for i in [2,4]:mark(i,a,b)
for i in [5,8]:mark(i,{**a,17:32},b,[16])
mark(1,{12:408},[1,2,3,9,11,13,14])
mark(6,{12:408,16:422,18:423},[1,2,3,9,11,13,14,17])
mark(3,{},[1,2,3,6,9,12,13,14])
mark(7,{16:422,17:'444+454'},[1,2,3,9,12,13,14])
save()
load(30)
a={2:'47+48',3:51,4:86,5:94,6:101,7:139,8:145,9:141,10:199,12:186,13:276,14:269}
b=[1,11,15]
for i in [1,6]:mark(i,a,b)
mark(3,{**a,16:350,18:85},b+[17])
mark(8,{**a,18:329},b+[17])
mark(2,{},[3,6,9,10,14,15])
mark(4,{18:360},[3,6,9,14,15,17])
mark(5,{},[3,6,9,12,13,14,15])
mark(7,{18:360},[3,6,9,12,13,14,15,17])
save()
