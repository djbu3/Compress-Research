"""Restricted current and historical same-object support. Status included."""
from screen import HERE,stream,pack,unpack
from bindings import views
from intervals import test
from lib import group,table,avg,interval
import itertools,time,resource

def prepare(h):
    # local object dictionary sorted by field, value, status
    frames=[{(field,*x) for field,values in state.items() for x in values}
            for state in h.values()]
    keys=sorted(set.union(*frames));ids={x:i for i,x in enumerate(keys)}
    return keys,[[ids[x] for x in f] for f in frames]
def incidence(keys,frames):
    return [[i for i,f in enumerate(frames) if j in f] for j in range(len(keys))]
def subsets(keys,frames):
    return {pair for f in frames for pair in itertools.combinations(sorted(f),2)
           if keys[pair[0]][0]!=keys[pair[1]][0]}
def allowed(keys):
    return [pair for pair in itertools.combinations(range(len(keys)),2) if keys[pair[0]][0]!=keys[pair[1]][0]]
def runs(nums):
    a=[]
    for i in nums:
        if not a or a[-1][1]+1<i:a.append([i,i])
        else:a[-1][1]=i
    return a
def encode_body(kind,h):
    a=[]
    for name,H in h.items():
        keys,frames=prepare(H)
        if kind=='P':
            pairs=subsets(keys,frames)
            edge=sum(1<<i for i,pair in enumerate(allowed(keys)) if pair in pairs)
            a.append([name,keys,sum(1<<j for j in frames[-1]),edge])
        else:
            ids=incidence(keys,frames)
            if kind=='I':
                width=len(frames)
                data=sum(1<<(width*j+i) for j,T in enumerate(ids) for i in T)
            else:data=[runs(T) for T in ids]
            a.append([name,keys,list(H),data])
    return a
def recover(kind,body):
    out={}
    for name,keys,current,data in body:
        keys=[tuple(x) for x in keys]
        if kind=='P':
            edges={p for i,p in enumerate(allowed(keys)) if (data>>i)&1}
            latest={j for j in range(len(keys)) if (current>>j)&1}
            timeline=None
        else:
            width=len(current)
            if kind=='I':
                ids=[[i for i in range(width) if (data>>(j*width+i))&1]
                     for j in range(len(keys))]
            else:ids=[[i for lo,hi in intervals for i in range(lo,hi+1)] for intervals in data]
            frames=[{j for j,x in enumerate(ids) if i in x} for i in range(width)]
            latest=frames[-1];edges=subsets(keys,frames);timeline=dict(zip(current,frames))
        out[name]=(keys,latest,edges,timeline)
    return out

def main():
    t0=time.process_time();start=time.perf_counter()
    A=[];prefix=0;bad=[]
    for i,h,r,p in stream():
        a=views(r,'carry',True)
        expected={}
        for name,obj in a.items():
            prev={}
            for t,s in obj.items():
                prev[t]=s;prefix+=1
                if test(prev)[1]:bad.append((i,name,t))
            # Verify pairwise feasibility supports every possible conjunction at final state.
            assert not test(obj)[1]
            keys,frames=prepare(obj)
            expected[name]=(keys,set(frames[-1]),subsets(keys,frames),dict(zip(obj,map(set,frames))))
        for code in ('plain','z','br'):
            for source in (0,1):
                for k in ('P','I','C','D'):
                    tic=time.perf_counter_ns()
                    body=encode_body(k,a) if k!='D' else r
                    b=pack(k.lower() if source else k,[h,body] if source else body,code)
                    cost=(time.perf_counter_ns()-tic)/1e3
                    m,y=unpack(b)
                    if m.islower():
                        H,y=y
                        assert H==h
                    assert m.upper()==k
                    if k=='D':assert y==r
                    else:
                        truth=recover(k,y)
                        assert truth.keys()==expected.keys()
                        for name,z in truth.items():
                            assert z[:3]==expected[name][:3]
                            if k!='P':assert z==expected[name]
                    A.append(dict(id=i,codec=code,source=source,kind=k,bytes=len(b),put_us=cost))
    table(HERE/'graphs.csv',A);B=[]
    lookup={(x['id'],x['codec'],x['source']):x['bytes'] for x in A if x['kind']=='I'}
    for (c,s,k),a in group(A,'codec source kind').items():
        B.append(dict(codec=c,source=s,kind=k,bytes=avg(x['bytes'] for x in a),put_us=avg(x['put_us'] for x in a),
                      **interval([x['bytes']-lookup[x['id'],c,s] for x in a])))
    table(HERE/'graph_means.csv',B)
    print('verified',len(A),'packets',prefix,'object prefixes',len(bad),'prefix closure failures',bad[:5])
    print('wall',time.perf_counter()-start,'cpu',time.process_time()-t0,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main()
