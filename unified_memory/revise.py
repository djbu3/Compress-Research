"""Append-only versioned decisions. Deliberately independent of the test key."""
from memory import *
def response(s):
    line=s.strip().strip('`').splitlines()
    p=line[0].strip().split('|') if len(line)==1 else []
    if len(p)!=4:return ['INVALID','','',[]]
    op,old,new,proof=[x.strip() for x in p]
    op=op.upper()
    if op not in ('READ','EDIT','MISS','ASK'):op='INVALID'
    cites=[int(x) for x in re.findall(r'\d+',proof)]
    def clean(x):return '' if x in ('-','–','—','?','') else x
    return [op,clean(old),clean(new),cites]
def normkey(v):return ' '.join(re.findall(r'\w+',v.casefold()))
def split(b):
    if b[:1]!=b'X':return b,[]
    n=int.from_bytes(b[1:5],'little'); k,x=unpack(b[5+n:]);assert k=='B'
    return b[5:5+n],x
def commit(base,answer,visible,incoming):
    # The base conversation bytes stay untouched. The journal stores scope and the incoming observation.
    # An action always refers to the earlier turns provided, never to a record chosen by the evaluator.
    op,old,new,cites=answer
    if op!='EDIT':return base,'defer' if op=='ASK' else 'pass'
    if not (old and new and cites) or normkey(old)==normkey(new):return base,'invalid'
    if not set(cites)<=set(refs(visible)):return base,'dangling'
    root,x=split(base)
    # Bind the requested value to a sorted citation set. Follow previous revisions of exactly that set.
    idx=sorted(set(cites))
    matches=[j for j,z in enumerate(x) if z[0]==idx and normkey(z[2])==normkey(old)]
    x.append([idx,old,new,incoming,matches[-1] if matches else -1])
    return b'X'+len(root).to_bytes(4,'little')+root+pack('B',x),'commit'
def replay(b):
    root,x=split(b);states={}
    for i,(scope,old,new,request,prior) in enumerate(x):
        if prior>=0:
            assert prior<i and x[prior][0]==scope and normkey(x[prior][2])==normkey(old)
            del states[prior]
        states[i]=(scope,old,new)
    return root,list(states.values())
