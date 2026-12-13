from pathlib import Path
import difflib,re,sys
c,*args=sys.argv[1:]
def read(name):
    t=Path(f'mid/conv-{c}/{name}.txt').read_text().splitlines()
    assert [int(l.split()[0]) for l in t]==list(range(1,len(t)+1))
    return [l.split(' ',1)[1] for l in t]
def align(k):
    if len(k)>1:
        return [(str(i),text) for i,text in enumerate(read(k),1)]
    a,b=read(k+'1'),read(k+'2')
    lines=[]
    for op,la,ha,lb,hb in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op=='equal':
            for x,y in zip(range(la,ha),range(lb,hb)):
                assert a[x]==b[y]
                i,j=str(x+1),str(y+1)
                lines.append((i if i==j else i+'/'+j,a[x]))
        else:
            lines.extend((f'{x+1}/-',a[x]) for x in range(la,ha))
            lines.extend((f'-/{y+1}',b[y]) for y in range(lb,hb))
    return lines
for x in args:
    k,_,sel=x.partition(':')
    a=align(k)
    lo,hi=map(int,sel.split('-')) if sel else (1,len(a))
    print(c,k,'display rows',len(a),'showing',lo,hi)
    last=''
    for label,t in a[lo-1:hi]:
        m=re.match(r'^(\d+ [A-Za-z]+,? \d{4}:?) (.*)$',t)
        if m:
            dt,t=m.groups()
            if last!=dt:print(dt)
            last=dt
        else:last=''
        print(label,t)
