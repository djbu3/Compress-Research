"""Held-out argument binding from the FewRel corpus. Never pass metadata to a model."""
import os, json, hashlib, re
from pathlib import Path
from collections import Counter, defaultdict
D=Path(__file__).resolve().parent
C=Path(os.environ.get('FEWREL_CACHE',Path.home()/'.cache'/'learned_structures'/'fewrel'))
PIDS=('P22','P25','P40')
def digest(x):
    if isinstance(x,str):x=x.encode()
    return hashlib.sha256(x).hexdigest()
def spans(row):
    """Keep unambiguous, single, non-overlapping contiguous mentions."""
    tokens=row['tokens']
    assert isinstance(tokens,list) and all(isinstance(w,str) for w in tokens)
    h,t=row['h'],row['t']
    if h[1]==t[1] or '@' in ''.join(tokens):return
    if len(h[2])!=1 or len(t[2])!=1:return
    a,b=h[2][0],t[2][0]
    if not a or not b or set(a)&set(b):return
    for pos in [a,b]:
        if pos!=list(range(pos[0],pos[-1]+1)):return
        assert 0<=pos[0]<=pos[-1]<len(tokens)
    x,y=sorted([a,b])
    return (' '.join(tokens[:x[0]]+['@']+tokens[x[-1]+1:y[0]]+['@']+tokens[y[-1]+1:]),int(a[0]<b[0]))
def panel():
    expected={k:h for h,k in [l.split() for l in (D/'source.sha256').read_text().splitlines()]}
    raw=[];which=Counter()
    for name in ['train_wiki','val_wiki']:
        file=name+'.json'
        data=(C/file).read_bytes()
        assert digest(data)==expected[file]
        d=json.loads(data)
        for pid in PIDS:
            for idx,row in enumerate(d.get(pid,[])):
                which[pid]+=1
                key=f'{name}/{pid}/{idx}'
                s=spans(row)
                if not s:continue
                t,head_first=s
                child_first=head_first^(pid=='P40')
                pair=frozenset((row['h'][1],row['t'][1]))
                raw.append((key,pair,t,child_first,pid))
    assert which=={k:700 for k in PIDS}
    dupe_text=set();dupe_pid=set();cell=defaultdict(list)
    for key,pair,t,y,pid in sorted(raw,key=lambda x:digest('structures-fewrel-v1/'+x[0])):
        if pair in dupe_pid or t.casefold() in dupe_text:continue
        dupe_pid.add(pair);dupe_text.add(t.casefold())
        cell[pid,y].append((key,t,y,pid))
    n=min(48,min(len(cell[pid,y]) for pid in PIDS for y in (0,1)))
    assert n>0
    chosen=[z for a in cell.values() for z in a[:n]]
    return chosen,{'sources':dict(which),'kept_spans':len(raw),'unique':len(dupe_pid),'eligible':{k+'/'+str(y):len(v) for (k,y),v in cell.items()},'n':n}
def fixtures():
    return [('i1',"@ is the child of @ .",1,'P22'),('i2',"@ has a daughter @ .",0,'P40'),('i3',"@ 's mother is @ .",1,'P25'),('i4',"@ is the father of @ .",0,'P22'),('i5',"@ is @ 's mother .",0,'P25'),('i6',"@ is the son of @ .",1,'P40')]
def expand(selected,names):
    assert len(names)==2 and names[0].casefold()!=names[1].casefold() and all(re.fullmatch('[A-Za-z]+',s) for s in names)
    out=[]
    for key,t,y,pid in selected:
        start,middle,end=t.split('@')
        for j,(a,b) in enumerate([names,names[::-1]]):
            txt=start+'@'+a+middle+'@'+b+end
            out.append(dict(text=txt,first=a,second=b,child=a if y else b,parent=b if y else a,
                            pid=pid,key=key,child_first=y,variant=j))
    return sorted(out,key=lambda z:digest('structures-present-v1/'+z['key']+'/'+str(z['variant'])))
def load(names=('Mira','Liam'),smoke=False):
    """Use only row['text'] as input. Keep all other fields in the offline grader."""
    if smoke:return expand(fixtures(),names)
    selected,_=panel()
    manifest=D/'panel.sha256'
    assert digest(serialize(selected))==manifest.read_text().strip()
    return expand(selected,names)
def serialize(selected):
    return json.dumps(selected,separators=(',',':'),sort_keys=True,ensure_ascii=False).encode()
def checks(items):
    total=len(items)
    assert total%12==0
    n=total//12
    by=defaultdict(list)
    for row in items:
        a,b=re.findall('@([A-Za-z]+)',row['text'])
        assert a==row['first'] and b==row['second'] and row['child_first']==int(a==row['child'])
        assert row['parent']==(b if a==row['child'] else a)
        by[row['key']].append(row)
    assert len(by)==6*n
    assert Counter((z['pid'],z['child_first']) for z in items)==Counter({(k,d):2*n for k in PIDS for d in (0,1)})
    for r,s in by.values():
        assert r['child']==s['parent'] and r['parent']==s['child'] and r['first']==s['second']
        assert re.sub('@[A-Za-z]+','@',r['text'])==re.sub('@[A-Za-z]+','@',s['text'])
    assert len({re.sub('@[A-Za-z]+','@',z['text']).casefold() for z in items})==len(by)
def selftest():
    checks(load(smoke=True))
    row={'tokens':'parent one had a child'.split(),'h':['child','Q0',[[4]]],'t':['parent one','Q1',[[0,1]]]}
    assert spans(row)==('@ had a @',0)
    assert spans(dict(row,h=row['t'],t=row['h']))==('@ had a @',1)
    for v in [[[1]],[[2,4]],[[3],[4]],[]]:
        assert not spans(dict(row,h=['x','Q0',v]))
    assert not spans(dict(row,h=['x','Q1',[[4]]]))
    print('smoke OK',len(load(smoke=True)))
if __name__=='__main__':
    import sys
    selftest()
    if '--seal' in sys.argv:
        sel,meta=panel()
        checks(expand(sel,('Mira','Liam')))
        print(meta)
        with open(D/'panel.sha256','x') as f:f.write(digest(serialize(sel))+'\n')
        print('sealed rows',len(sel))
    if '--verify' in sys.argv:
        checks(load());print('sealed verification passed')
