"""Append-only versioned decisions. Deliberately independent of the test key."""
from memory import *
from journal import change, response, deliver, normkey
def split(b):
    if b[:1]!=b'X':return b,[]
    n=int.from_bytes(b[1:5],'little'); k,x=unpack(b[5+n:]);assert k=='B'
    return b[5:5+n],x
def commit(base,answer,visible,incoming):
    # The base conversation bytes stay untouched. The journal stores scope and the incoming observation.
    # An action always refers to the earlier turns provided, never to a record chosen by the evaluator.
    root,x=split(base)
    patch,status=change(x,answer,visible,incoming)
    if patch is None:return base,status
    x.append(patch)
    return b'X'+len(root).to_bytes(4,'little')+root+pack('B',x),'commit'
def replay(b):
    root,x=split(b);states={}
    for i,(scope,old,new,request,prior) in enumerate(x):
        if prior>=0:
            assert prior<i and x[prior][0]==scope and normkey(x[prior][2])==normkey(old)
            del states[prior]
        states[i]=(scope,old,new)
    return root,list(states.values())
