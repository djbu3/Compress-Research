"""Ablations on actual source and memory bytes, without questions or labels."""
import itertools, math, statistics, time, resource, zlib, json
from pathlib import Path
from memory import compact, restore, snapshots, expand, factor, brotli, pack, unpack
from lib import avg, interval, read, dump, table, group, enc

HERE = Path(__file__).resolve().parent
DATA = Path('results/packets.json.gz')
# Binary flags 1,2,4,8 select dictionary columns. 16 means relative time,
# 32 means column-major, 64 means a retained source, 128 means copy references.
BINARY = dict(rows_abs=0, rows=16, objects=17, fields=18, values=20,
              statuses=24, all_tables=31, columns=48, columns_tables=63)
SCHEMA = {**BINARY, **{'both_'+k:v+64 for k,v in BINARY.items()},
          'source':1,'both_copy':208,'both_split':2}
JSON = dict(raw='R',delta='D',factor='F',version='V',
            joint='J',joint_plain='L',view_source='U')
# Allocate first bytes distinctly from the JSON ASCII tags.
ID = {k:i for i,k in enumerate(SCHEMA)}
REV = {i:k for k,i in ID.items()}
RJ = {v.encode()[0]:k for k,v in JSON.items()}
assert not (set(REV) & set(RJ))

def stream():
    for hid,p in sorted(read(DATA).items()):
        _, (h,f) = unpack(bytes.fromhex(p['joint']))
        d = expand(f)
        assert unpack(bytes.fromhex(p['delta']))==('D',d)
        assert compact(restore(h)) == h
        yield hid,h,d,p

def ui(x):
    assert x>=0
    b = bytearray()
    while x>=128:
        b.append(128|(x&127))
        x >>= 7
    b.append(x)
    return bytes(b)

class Cursor:
    def __init__(self,b):self.b=b; self.pos=0
    def take(self,n):
        x=self.b[self.pos:self.pos+n];self.pos+=n
        assert len(x)==n
        return x
    def num(self):
        x=0;shift=0
        while True:
            v=self.b[self.pos];self.pos+=1
            x|=(v&127)<<shift
            if v<128:return x
            shift+=7
    def string(self):return self.take(self.num()).decode()
    def source(self):
        n=self.num();roles=int.from_bytes(self.take((n+7)//8),'little')
        h=[]
        for j in range(n):
            end=self.b.index(0,self.pos)
            v=self.b[self.pos:end].replace(b'\x010',b'\x00').replace(b'\x011',b'\x01')
            self.pos=end+1
            h.append('UA'[(roles>>j)&1]+v.decode())
        return h

def src(h):
    rolebits=sum((t[0]=='A')<<j for j,t in enumerate(h))
    assert all(t[:1] in ('U','A') for t in h)
    return ui(len(h))+rolebits.to_bytes((len(h)+7)//8,'little')+b''.join(
        t[1:].encode().replace(b'\x01',b'\x011').replace(b'\x00',b'\x010')+b'\0' for t in h)

def at(n,col):
    return itertools.product(range(n),range(4)) if not col else (
        (j,k) for k in range(4) for j in range(n))

def changes(h,r,opt):
    buf=bytearray(ui(len(r)));prev=0
    # All timestamp lists precede the four attributes.
    for t,*_ in r:
        buf.extend(ui(len(t)))
        for y in t[:-1]:buf.extend(ui(y))
        buf.extend(ui(t[-1]-prev if opt&16 else t[-1]))
        prev=t[-1]
    txt=b'\0'.join(t[1:].encode() for t in h) if opt&128 else None
    tabs=[{} for _ in range(4)]
    for j,k in at(len(r),opt&32):
        v=r[j][k+1]
        if opt&(1<<k):
            idx=tabs[k].get(v,0)
            buf.extend(ui(idx))
            if idx:continue
            tabs[k][v]=len(tabs[k])+1
        w=v.encode()
        if opt&128 and k==2:
            idx=txt.find(w) if b'\0' not in w else -1
            if idx>=0 and len(ui(idx))<len(w):
                buf.extend(ui(len(w)*2+1));buf.extend(ui(idx));continue
            buf.extend(ui(len(w)*2))
        else:buf.extend(ui(len(w)))
        buf.extend(w)
    return bytes(buf)

def recover(z,h,opt):
    n=z.num();r=[];prev=0
    for _ in range(n):
        t=[z.num() for j in range(z.num()-1)]
        prev=z.num()+(prev if opt&16 else 0)
        r.append([t+[prev],None,None,None,None])
    txt=b'\0'.join(t[1:].encode() for t in h) if opt&128 else None
    tabs=[[] for _ in range(4)]
    for j,k in at(n,opt&32):
        if opt&(1<<k):
            idx=z.num()
            if idx:r[j][k+1]=tabs[k][idx-1];continue
        if opt&128 and k==2:
            a=z.num()
            if a&1:
                i=z.num();v=txt[i:i+a//2].decode()
            else:v=z.take(a//2).decode()
        else:v=z.string()
        r[j][k+1]=v
        if opt&(1<<k):tabs[k].append(v)
    return r

def encode(name,h,r,c):
    if name in JSON:
        x={'raw':lambda:h,'delta':lambda:r,'factor':lambda:factor(r),
           'version':lambda:snapshots(r),'joint':lambda:[h,factor(r)],
           'joint_plain':lambda:[h,r],'view_source':lambda:[h,snapshots(r)]}[name]()
        return pack(JSON[name],x,c)
    if name=='both_split':
        a=encode('source',h,r,c)
        return b's'+ui(len(a))+a+encode('rows',h,r,c)
    opt=SCHEMA[name]
    y=bytes([ID[name]])
    if name=='source' or opt&64:y+=src(h)
    if name!='source':y+=changes(h,r,opt)
    return b'b'+brotli(y) if c=='br' else b'z'+zlib.compress(y,9) if c=='z' else b'p'+y

def decode(b):
    if b[:1]==b's':
        z=Cursor(b[1:]);t,h,_=decode(z.take(z.num()));u,_,r=decode(z.b[z.pos:])
        assert t=='source' and u=='rows'
        return 'both_split',h,r
    a=brotli(b[1:],True) if b[:1]==b'b' else zlib.decompress(b[1:]) if b[:1]==b'z' else b[1:]
    if a[0] in RJ:
        name=RJ[a[0]];x=json.loads(a[1:]);h=None
        if name=='raw':return name,x,None
        if name in ['joint','joint_plain','view_source']:h,x=x
        return name,h,(expand(x) if name in ['joint','factor'] else x)
    name=REV[a[0]];opt=SCHEMA[name];z=Cursor(a[1:])
    h=z.source() if name=='source' or opt&64 else None
    r=None if name=='source' else recover(z,h,opt)
    assert z.pos==len(z.b)
    return name,h,r

def measure(fn,*args):
    times=[]
    for _ in range(3):
        tic=time.perf_counter_ns();v=fn(*args);times.append(time.perf_counter_ns()-tic)
    return v,statistics.median(times)/1e3

def run_codecs():
    A=[];times=[]
    source=list(stream())
    for c in ['plain','z','br']:
        t=time.perf_counter()
        for hid,h,r,p in source:
            for name in [*JSON,*SCHEMA]:
                b,put=measure(encode,name,h,r,c)
                (k,hh,rr),get=measure(decode,b)
                assert k==name
                if c=='br' and k in JSON:assert bytes.fromhex(p[k])==b
                assert hh==(h if name.startswith('both_') or name in
                        ['raw','source','view_source','joint','joint_plain'] else None)
                if name in ('version','view_source'):assert rr==snapshots(r)
                elif name in ('raw','source'):assert rr is None
                else:assert rr==r and snapshots(rr)==snapshots(r)
                A.append(dict(id=hid,codec=c,method=name,bytes=len(b),put_us=put,get_us=get,
                              rows=len(r),turns=len(h)))
        elapsed=time.perf_counter()-t
        times.append(dict(test=c,seconds=elapsed))
        print(c,len(A),round(elapsed,3))
    table(HERE/'packets.csv',A)
    data={(x['id'],x['codec'],x['method']):x for x in A}
    B=[]
    for (c,k),a in group(A,'codec method').items():
        comp={'factor':'delta','version':'delta','joint':'joint_plain','joint_plain':'view_source',
              'source':'raw','rows':'delta','both_rows':'joint_plain','rows_abs':'rows',
              'both_split':'both_rows','both_rows_abs':'both_rows','columns_tables':'columns',
              'both_columns_tables':'both_columns'}.get(k,'both_rows' if k.startswith('both_') else
                  ('rows' if k in SCHEMA else k))
        y=[x['bytes']-data[x['id'],c,comp]['bytes'] for x in a]
        B.append(dict(codec=c,method=k,bytes=avg(x['bytes'] for x in a),put_us=avg(x['put_us'] for x in a),
           get_us=avg(x['get_us'] for x in a),baseline=comp,wins=sum(d<0 for d in y),
           ties=y.count(0),**interval(y)))
    table(HERE/'summary.csv',B)
    return times

def replay():
    t=time.perf_counter();A=[]
    for hid,h,r,p in stream():
        for k in ['both_rows','both_copy','both_all_tables','joint','joint_plain','both_split']:
            old=None;traffic=0;tic=time.perf_counter_ns()
            for j,line in enumerate(h):
                prior,rows=decode(old)[1:] if old else ([],[])
                updates=[z for z in r if z[0][-1]==j]
                new=encode(k,prior+[line],rows+updates,'br')
                traffic+=len(new);old=new
            us=(time.perf_counter_ns()-tic)/1e3/len(h)
            assert old==encode(k,h,r,'br') and decode(old)[1:]==(h,r)
            A.append(dict(id=hid,method=k,steps=len(h),final_bytes=len(old),traffic=traffic,update_us=us))
    table(HERE/'replay.csv',A)
    return time.perf_counter()-t

if __name__=='__main__':
    t0=time.process_time()
    times=run_codecs()
    elapsed=replay()
    times.append(dict(test='replay',seconds=elapsed));table(HERE/'times.csv',times)
    print('replay',round(elapsed,3),'cpu',time.process_time()-t0,'maxrss_KiB',
          resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
