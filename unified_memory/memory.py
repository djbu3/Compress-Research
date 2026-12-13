"""User state codecs and version executor. No request, reference or test dependencies."""
from lib import *
import ctypes as c
import struct
encb=c.CDLL('libbrotlienc.so.1').BrotliEncoderCompress
decb=c.CDLL('libbrotlidec.so.1').BrotliDecoderDecompress
S=c.c_size_t
def brotli(b,decode=False,expected=1<<18):
    dest=c.create_string_buffer(expected if decode else 256+2*len(b));n=S(len(dest))
    if decode:ok=decb(S(len(b)),b,c.byref(n),dest)
    else:ok=encb(6,18,1,S(len(b)),b,c.byref(n),dest)
    if ok!=1:raise ValueError('Brotli buffer or decode error')
    return dest.raw[:n.value]
def pack(mode,x,codec='br'):
    # Full byte packet. Schema is identified by its tag. Same codec choice throughout.
    b=mode.encode()+enc(x)
    if codec=='br' and len(b)>1<<18:return b'B'+len(b).to_bytes(8,'little')+brotli(b)
    return (b'b'+brotli(b) if codec=='br' else b'z'+zlib.compress(b,9) if codec=='z' else b'p'+b)
def unpack(pkt):
    b=brotli(pkt[9:],True,int.from_bytes(pkt[1:9],'little')) if pkt[:1]==b'B' else brotli(pkt[1:],True) if pkt[:1]==b'b' else zlib.decompress(pkt[1:]) if pkt[:1]==b'z' else pkt[1:]
    return b[:1].decode(),json.loads(b[1:])
def compact(h):
    assert all(x.startswith(('User: ','Assistant: ')) for x in h)
    return [x[0]+x.partition(': ')[2] for x in h]
def restore(s):return [('User' if x[0]=='U' else 'Assistant')+': '+x[1:] for x in s]
def line(i):return '['+','.join(map(str,i))+'] '
def source(h):return [line([i])+x for i,x in enumerate(h)]
def refs(s):
    return sorted(set(int(i) for z in re.findall(r'\[([0-9 ,]+)\]',s) for i in re.findall('[0-9]+',z)))
def parse(s,n):
    changes=[];reject=[]
    for x in s.splitlines():
        if not x.strip():continue
        m=re.match(r'^\s*[-*]?\s*\[([0-9 ,]+)\]\s*\|?\s*(.+?)\s*$',x)
        if not m:reject.append(x);continue
        k=refs('['+m[1]+']');cols=[u.strip() for u in m[2].strip('|').split('|')]
        if len(cols)!=4 or not all(cols) or not k or k[-1]>=n:reject.append(x);continue
        changes.append([k,*cols])
    # Timestamp = latest supporting source turn. Stable order for multiple reports on a turn.
    return sorted(changes,key=lambda r:r[0][-1]),reject
def factor(rows):
    inv={};flat=[];last=0
    for ts,*cols in rows:
        t=ts[-1];flat.append([t-last,ts[:-1],*[inv.setdefault(col,len(inv)) for col in cols]]);last=t
    return [list(inv),flat]
def expand(x):
    table,flat=x;last=0;rows=[]
    for dt,prior,*idx in flat:
        last+=dt;rows.append([prior+[last],*[table[i] for i in idx]])
    return rows
def snapshots(rows):
    # Preserve every simultaneous attribute patch, including multiple values in a field.
    states={};out=[]
    for tgroup in group_turn(rows):
        grouped=defaultdict(lambda:defaultdict(list))
        for ts,obj,k,v,status in tgroup:grouped[obj][k].append([v,status,ts])
        for obj,patch in grouped.items():
            state=states.setdefault(obj,{})
            state.update(patch)
            out.append([tgroup[0][0][-1],obj,dict(state)])
    return out
def group_turn(rows):
    from itertools import groupby
    for _,x in groupby(rows,key=lambda r:r[0][-1]):yield list(x)
def render(rows,kind):
    if kind=='atomv':
        return [line(t)+o+' '+k+' = '+v+' ('+s+')' for t,o,k,v,s in rows]
    if kind=='graph':
        return [line(t)+'('+o+') -'+k+'-> ('+v+') '+s for t,o,k,v,s in rows]
    if kind=='versions':
        return [obj+' @'+str(t)+': '+'; '.join(k+' '+v+' ('+s+') '+line(ts).strip()
                for k,a in state.items() for v,s,ts in a) for t,obj,state in snapshots(rows)]
    raise KeyError(kind)
def build(h,g):
    raw=compact(h);r,bad=parse(g['updates'],len(h));f=factor(r)
    assert expand(f)==r
    sources={'raw':('R',raw),'event':('E',g['event']),'atom':('A',g['atom']),
             'delta':('D',r),'factor':('F',f),'version':('V',snapshots(r)),
             'joint':('J',[raw,f]),'joint_plain':('L',[raw,r]),
             'event_source':('S',[raw,g['event']]),'atom_source':('T',[raw,g['atom']]),
             'view_source':('U',[raw,snapshots(r)])}
    return sources,bad
def decode(pkt):
    k,x=unpack(pkt)
    if k=='R':return {'raw':source(restore(x))}
    if k in ['E','A']:return {('event' if k=='E' else 'atom'):x.splitlines()}
    if k in ['T','S']:return {'raw':source(restore(x[0])),('atom' if k=='T' else 'event'):x[1].splitlines()}
    if k in ['J','L']:d={'raw':source(restore(x[0]))};x=x[1]
    else:d={}
    assert k in ['J','F','L','D']
    rows=expand(x) if k in ['J','F'] else x
    d.update({name:render(rows,name) for name in ['atomv','graph','versions']})
    return d
def ingest(old,new_turns,new_rows):
    # Incremental source and binding state. The caller supplies fresh reports in absolute turn time.
    if old is None:h,r=[],[]
    else:
        k,(h,f)=unpack(old);assert k=='J';r=expand(f)
    assert all(len(h)<=a[0][-1]<len(h)+len(new_turns) for a in new_rows)
    return pack('J',[h+compact(new_turns),factor(r+new_rows)])
