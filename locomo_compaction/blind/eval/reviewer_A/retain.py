"""Encode the reviewer's assessments from anonymized rows displayed by blind/seek.py."""
from pathlib import Path
from collections import Counter
import sys,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from seek import index
def load(c):
    global rows,states,labels,file
    states,rows=index('conv-'+str(c))
    labels={'states':{},'spans':{}}
    file=here/f'retention-{c}.json'
def mark(s,yes,part=(),conflict=(),uncertain=()):
    sid=f's{s:02}'
    codes=['A']*states[sid]['n']
    refs=[]
    for lab,keys in [('E',yes),('P',part),('C',conflict),('U',uncertain)]:
        for i in sorted(keys):
            assert codes[i-1]=='A'
            codes[i-1]=lab
            if lab=='E':
                refs.append('+'.join(str(rows[int(n)-1][1][sid]) for n in str(yes[i]).split('+')))
    labels['states'][sid]=''.join(codes)
    labels['spans'][sid]=refs
def save():
    assert set(labels['states'])==set(states)
    if file.exists():
        assert json.loads(file.read_text())==labels
    else:
        with file.open('x') as f:json.dump(labels,f,indent=1)
    print(file.name,len(states),Counter(''.join(labels['states'].values())))
load(42)
a={1:89,2:'79+81',3:97,4:147,5:'155+157',6:158,7:237,8:243,9:232,11:314,13:408,14:'408+409'}
b={3:549,4:568,5:'572+573',6:566,9:549,12:623}
mark(1,{2:1,9:1,11:1},[1,3,4,5,6,7,8,10,12,13,14,17])
mark(2,a,[10,12,15])
mark(3,{9:506},[1,3,4,5,7,8,13,14,15,17])
mark(4,{**b,16:701,17:701},[1,2,7,8,10,11,13,14,15,18])
mark(5,{2:'79+81',17:715},[1,3,4,7,8,9,15])
mark(6,b,[1,2,7,8,10,11,13,14,15])
mark(7,{**a,16:743,17:743},[10,12,15,18])
save()
load(43)
a={1:'75+78',2:'445+446+447',3:79,5:149,6:153,7:232,8:'217+218',12:315}
b={3:543,5:561,6:566,9:581,10:610,12:'607+608',14:637,15:634}
ap=[4,9,10,11,13,14,15]
bp=[1,2,4,7,8,11,13]
mark(1,a,ap)
mark(2,{1:467,3:467},[2,4,9,12,13,14,16])
mark(3,{},[1,3,4,5,6,13,16])
mark(4,a,ap+[16,17,18])
mark(5,b,bp)
mark(6,{},[1,2,3,4,9,11,12,13,14,16])
mark(7,{**b,17:665},bp+[16,18])
save()
load(44)
a={1:99,2:'220+231',5:'158+172+176',7:247,8:265,9:262,11:251,12:134,13:386,15:'128+129'}
ap=[3,4,6,10,14]
b={2:'521+522+523'}
bp=[1,3,4,7,8,9,11,12,14,15]
d={2:'673+724',8:648,9:645,11:679,12:596,13:711,15:595}
dp=[1,3,4,10,14]
cp=[1,3,4,7,8,9,11,14,15]
mark(1,{**a,16:466,17:473,18:'475+482'},ap)
mark(2,{**b,16:527},bp+[17,18])
mark(3,{12:'539+558'},[1,2,3,4,9,11,13,15])
mark(4,{2:564,12:564,13:564},cp)
mark(5,a,ap)
mark(6,{2:566,12:566,13:566,18:567},cp+[16,17])
mark(7,{**d,17:748},dp+[16,18],[7])
mark(8,d,dp,[7])
mark(9,b,bp)
save()
