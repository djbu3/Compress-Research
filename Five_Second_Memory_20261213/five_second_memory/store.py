"""Visible observation stream to persisted text. The simulation's grammar is public."""
from functools import lru_cache
from collections import defaultdict
import zlib,struct
from tokenizers import Tokenizer
from world import render,parse
enc=Tokenizer.from_file('assets/tokenizer.json')
@lru_cache(65536)
def count(x):return len(enc.encode(x,add_special_tokens=False).ids)
def binary(s):
    b=zlib.compress(s.encode(),6)
    return struct.pack('<I',len(b))+b
def plain(b):
    assert struct.unpack('<I',b[:4])[0]==len(b)-4
    return zlib.decompress(b[4:]).decode()
def pack(rows,kind):
    if kind=='raw':return ''.join(render(f)+'\n' for f in rows)
    return ''.join('\t'.join(f)+'\n' for f in rows)
def unpack(s,kind):
    if kind=='raw':return [parse(l) for l in s.splitlines()]
    return [tuple(l.split('\t')) for l in s.splitlines()]
def update(s,incoming,kind):
    old=unpack(s,kind)
    new=[parse(x) if isinstance(x,str) else tuple(x) for x in incoming]
    allrows=old+new
    if kind=='raw':return pack(allrows,kind)
    rows=list(dict.fromkeys(allrows))
    if kind=='latest':
        last={}
        for f in rows:
            if f[:2] not in last or last[f[:2]][3]<=f[3]:last[f[:2]]=f
        rows=list(last.values())
    elif kind=='omit':rows=[f for f in rows if f[1]!='mentor']
    elif kind=='blank':rows=[]
    elif kind=='swap':rows=old+[(s,r,o,'1990-01-01',p) for s,r,o,t,p in new]
    elif kind=='flip':rows=old+[(o,r,s,t,p) if r in ('mentor','partner') else (s,r,o,t,p) for s,r,o,t,p in new]
    elif kind=='assert':rows=[(*f[:4],'confirmed') for f in rows]
    return pack(rows,kind)
def group_rows(rows,kind):
    if kind!='event':return [[f] for f in rows]
    d=defaultdict(list)
    for f in rows:d[(f[0],f[3])].append(f)
    return [v[i:i+3] for v in d.values() for i in range(0,len(v),3)]
def load(s,kind):
    return ['\n'.join(render(f) for f in g)+'\n' for g in group_rows(unpack(s,kind),kind)]
