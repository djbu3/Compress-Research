"""All data-dependent information used by this writer must enter via update or decode."""
from datetime import date
from collections import defaultdict
import numpy as np
import store, world, rank
CODES=('table','runs','status','ord','delta','dict','column','runstatus')
def encode(mode,rows):
    if mode=='sentences':return ''.join(world.render(f)+'\n' for f in rows)
    if mode=='column':return ''.join('\t'.join(c)+'\n' for c in zip(*rows))
    dates={};last='';out=[]
    for a,b,c,d,e in rows:
        t=d
        if mode=='dict':t=str(dates.setdefault(d,len(dates)))
        if mode in ('runs','runstatus') and last==d:t=''
        if mode in ('ord','delta'):
            t=str(date.fromisoformat(d).toordinal()-(date.fromisoformat(last).toordinal() if last and mode=='delta' else 0))
        if mode in ('status','runstatus') and e=='confirmed':e=''
        out.append('\t'.join((a,b,c,t,e))+'\n');last=d
    if mode=='dict':out.insert(0,'\t'.join(dates)+'\n')
    return ''.join(out)
def decode(mode,text):
    if mode=='sentences':return list(map(world.parse,text.splitlines()))
    lines=[l.split('\t') for l in text.splitlines()]
    if mode=='column':return list(zip(*lines,strict=True))
    if mode=='dict':days=lines.pop(0)
    out=[];last=''
    for a,b,c,d,e in lines:
        if mode=='dict':d=days[int(d)]
        if mode in ('runs','runstatus') and not d:d=last
        if mode in ('ord','delta'):
            d=date.fromordinal(int(d)+(date.fromisoformat(last).toordinal() if last and mode=='delta' else 0)).isoformat()
        if mode in ('status','runstatus') and not e:e='confirmed'
        out.append((a,b,c,d,e));last=d
    return out
def recover(mode,blob):
    if not blob:return []
    if mode=='minbyte':mode,blob=CODES[int(blob[:1])],blob[1:]
    return decode(mode,store.plain(blob))
def update(mode,prior,sentences):
    rows=recover(mode,prior)+[world.parse(s) for s in sentences]
    if mode not in ('sentences','allrows'):rows=list(dict.fromkeys(rows))
    if mode=='minbyte':
        return min((str(i).encode()+store.binary(encode(v,rows)) for i,v in enumerate(CODES)),key=len)
    return store.binary(encode(mode,rows))
def groups(mode,facts):
    if mode=='slab':return [facts[j:j+3] for j in range(0,len(facts),3)]
    if mode in ('timeline','timepacked'):
        d=defaultdict(list)
        for f in facts:d[f[:2]].append(f)
        return list(d.values())
    return store.group_rows(facts,'event' if mode in ('event','eventbm','split') else 'atomic')
def show(mode,group):
    if mode=='typed':return encode('table',group)
    if mode=='typedday':return encode('ord',group)
    if mode=='timepacked':
        a,b=group[0][:2]
        return '\t'.join([a,b]+[s for f in group for s in f[2:]])+'\n'
    return encode('sentences',group)
def interpret(mode,s):
    if mode=='typed':return decode('table',s)
    if mode=='typedday':return decode('ord',s)
    if mode=='timepacked':
        out=[]
        for l in s.splitlines():
            a,b,*fields=l.split('\t')
            assert len(fields)%3==0
            out.extend((a,b,*fields[i:i+3]) for i in range(0,len(fields),3))
        return out
    return decode('sentences',s)
class Access:
    def __init__(self,mode,facts):
        G=groups(mode,facts);P={f:i for i,f in enumerate(facts)}
        self.mode=mode
        docs=[encode('sentences',g) for g in G] if mode=='eventbm' else [world.render(f)+'\n' for f in facts]
        self.idx=rank.Index(docs,[store.count(x) for x in docs])
        self.bundled=mode in ('event','timeline','timepacked','slab','split')
        self.members=[[P[f] for f in g] for g in G]
        self.docs=tuple(docs if mode=='split' else [show(mode,g) for g in G])
        self.cost=np.array(list(map(store.count,self.docs)));self.cost.setflags(write=False)
    def rank(self,q):
        _,s=self.idx.query(q)
        if self.bundled:s=[max(s[i] for i in group) for group in self.members]
        order=rank.ix(s)
        if self.mode=='split':order=np.array([i for j in order for i in self.members[j]])
        return order
