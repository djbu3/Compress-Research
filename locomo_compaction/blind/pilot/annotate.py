"""Pilot Codex decisions. Format maps each fully retained target to memory line(s)."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
states=json.loads((root/'public/conv-41/states.json').read_text())
labels=json.loads((root/'labels/conv-41.json').read_text())
def parse(s):
    result=set()
    for token in s.split():
        i,*j=map(int,token.split('-'));result.update(range(i,j[0]+1) if j else [i])
    return result
def mark(s,yes,part='',contradict='',unknown=''):
    sid=f's{s:02}';n=states[sid]['n']
    marks={}
    for chunk in yes.split():
        target,lines=chunk.split(':')
        for x in parse(target):
            assert x not in marks
            marks[x]=int(lines) if lines.isdigit() else lines
    result=['A']*n
    for code,keys in [('E',marks),('P',parse(part)),('C',parse(contradict)),('U',parse(unknown))]:
        for i in keys:
            assert result[i-1]=='A',(s,code,i)
            result[i-1]=code
    labels['states'][sid]=''.join(result)
    labels['spans'][sid]=[marks[i] for i in sorted(marks)]

mark(1,'1:1 3:2 7:4 11:5 13-14:7 21-23:8 27:6',
     '2 4-6 12 18-20 24-26')
mark(2,'3:1 13:2+3 29:1 40:4 44:4 61:6 65:6 67:7',
     '28 30 32-33 35 38 41-42 45-46 48 54-58 62-64 66 68-70')
s34y='1:1 3:2 7:4 11:5 13-14:12 21-23:10 24-25:7 27:9 29:18 30:14 32:15 33:19 34-35:20 36:21 37-38:22 39-42:23 48:17'
s34p='2 4-6 12 18-20 26 43-47 58'
mark(3,s34y+' 71-76:26 77:25 78:27+28 79-83:26+28 84-88:29+30 89:31 90-91:31+32 92:33 93:21',
     s34p,'28')
mark(4,s34y,s34p,'28')
mark(5,'37:9 75-76:1 79-80:2 82:3 84-87:4 94-95:5 96:7 98:6',
      '38 71-74 77-78 81 83 88 92-93 97 99-103')
s6='1:1 3:2 7:4 11:5 13-14:12 21-23:10 24-25:7 27:9'
p6='2 4-6 12 18-20 26'
s10='1:1 3:2 7:4 11:5 21-23:10 24-25:7 27:9'
p10=p6+' 13-14'
mark(6,s6,p6)
mark(7,s10+' 29:13',p6+' 13-14 30 32 49-52','28')
mark(8,'3:2 7-8:1 11:3 13-14:4 15-16:3 21-23:4+5 24-25:6','1-2 4-6 12 17-20 26-27')
mark(9,'3:1 7:7 13:3 29:1 33:3 37:8 40:4 44:6 48:6 61:4 65:4 67:5',
     '11-12 28 30 32 35 38-39 41-42 45-46 49-52 62-64 66 68-70')
mark(10,s10,p10)
mark(11,'75-76:1 79-81:2 82:3 84-87:4 94-95:5 98-99:6',
     '37-38 71-74 77-78 83 88 92-93 96-97 100-103')
s16='3:1 7:1 13-16:1+2 18-19:2 21-23:3 24-25:4'
p16='1-2 4-6 8 11-12 17 20 26-27'
mark(12,s16+' 29:5 30:6 40:7 49-51:8 54:9 65:10 67:11 75-76:13 79-80:14 82:14 84-88:15 94-95:16 96:19 98:17 100:17',
     p16+' 28 32-33 37 39 41-48 52 55-58 61-64 66 68 70-74 77-78 81 83 89-93 97 99 101-103')
# Same wording on all relevant assertions as s08.
mark(13,'3:2 7-8:1 11:3 13-14:4 15-16:3 21-23:4+5 24-25:6','1-2 4-6 12 17-20 26-27')
s14='1:1 3:2 7:4 11:5 13-14:9 21-23:8 27:6 29:12 30:6+13 32:14 36:19 37-38:20 39-42:21 43:22 54:18'
p14='2 4-6 12 18-20 24-26 31 33 35 44-52 55-57'
mark(14,s14,p14,'28')
mark(15,s14+' 75-76:25 82:26 89:28 90-91:28+29 92:30 93:19 95:27',p14+' 71-74 77-81 83-88 94','28')
mark(16,s16,p16)
mark(17,s16+' 29:5 30:6 40:7 49-51:8 54:9 65:10 67:11',
     p16+' 28 32-33 37 39 41-48 52 55-58 61-64 66 68 70')
mark(18,s10+' 29:13 73:18 78-80:15+18 82:15 84-87:16 97-99:17',
     p6+' 13-14 30 32 49-52 71-72 74-77 81 83 88 92 100','28')
mark(19,'1:1 3:2 7:4 11:5 13-14:9 21-23:8 27:6',
     '2 4-6 12 18-20 24-26')
s20='1:1 3:2 7:4 11:5 13-14:7 21-23:8 27:6 32:9 65:12 67-68:11'
p20='2 4-6 12 18-20 24-26 28 31 33 37-38 41 43-47 58 61-64 66 69-70'
mark(20,s20+' 29-30:15 36:16 39:16 40:17 42:17 48:17 59-60:13',p20)
mark(21,s20+' 29-30:14 36:15 39:21 40:24 42:24 48:24 59-60:24 75-76:18 79-80:23 84-87:17 91:19',
     p20+' 35 71 78 81-83 88 90 92-93 96 100 103')
if __name__=='__main__':
    from collections import Counter
    assert all(labels['states'].values())
    path=root/'labels/retention-41.json'
    with path.open('x') as w: json.dump({k:labels[k] for k in ['states','spans']},w,indent=1)
    print(Counter(''.join(labels['states'].values())))
