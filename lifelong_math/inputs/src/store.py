"""Online admission. Each transition parses the previous serialized state and the current batch only."""
from memory import *
from functools import lru_cache
SMALL=set('the and you your that into with they from for has had have she him her his was were are will but not this can their how thanks like would some about yours that you really what when your our all yeah very yes much just sounds know good great glad hope nice should been been enjoy who any did awesome happy too out it them love could there'.split())
@lru_cache(30000)
def features(l):
    m=DATE.match(l);s=m[2] if m else l
    speak=s.split('| ',1)[-1]
    t=words(speak);u=set(w for w in t if len(w)>2 and w not in SMALL)
    has1=bool(re.search(r"\b(I|my|mine|our|we|me)\b",speak,re.I))
    temporal=bool(re.search(r"\b(yesterday|week|year|today|month|ago|next|last|tomorrow|since|day|monday|tuesday|wednesday|thursday|friday|saturday|sunday|birthday|before|after|recently)\b",speak,re.I))
    prop=min(4,len(re.findall(r'\b(?!I\b)[A-Z][a-z]{2,}\b',speak[1:])))
    substantive=bool(re.search(r'\b(got|bought|signed|met|had|adopted|went|joined|won|started|decided|finished|gotten|moved|gave|received|visited|found|called|named|made|since|became|attended|took|went|returned|lost|adopt|working|planning|learned|gave|shared|first)\b',speak,re.I))
    factor=1+.7*has1+.85*temporal+.9*bool(re.search('[0-9]',speak))+.32*prop+.65*substantive-.45*('?' in speak)
    return u,factor,tokens((m[2] if m else '!'+l)+'\n')
def choose(old,new,cap,policy):
    lines=old+new
    if cap==0 or tokens(pack(lines))<=cap:return lines
    if policy=='fifo':order=list(reversed(range(len(lines))))
    elif policy=='old':order=list(range(len(lines)))
    elif policy=='random':order=sorted(range(len(lines)),key=lambda i:sha('17/'+lines[i]))
    else:
        desc=[features(l) for l in lines]
        df=collections.Counter(t for u,_,_ in desc for t in u)
        if policy in ('detail','density','rare','long'):
            def val(i):
                u,f,n=desc[i]
                if policy=='long':return n
                if policy=='density':return f*(1+len(u))**.45/(n+7)**.88
                if policy=='rare':return sum(math.log((len(lines)+1)/(1+df[t])) for t in sorted(u))/(n+7)**.7
                return f*(1+len(u))**.32/(n+7)**.38
            order=sorted(range(len(lines)),key=lambda i:(-val(i),-i))
        elif policy=='diverse':
            # Weighted token coverage with diminishing returns. Lazy greedy on the live pool only.
            import heapq
            covered=collections.Counter()
            def val(i):
                u,f,n=desc[i]
                return (f+1)**1.1*(1+sum(1/(1+covered[t]) for t in sorted(u)))**.65/(n+7)**.68
            heap=[(-val(i),-i) for i in range(len(lines))];heapq.heapify(heap)
            order=[]
            while heap:
                _,j=heapq.heappop(heap);score=-val(-j)
                if heap and (score,j)>heap[0]:
                    heapq.heappush(heap,(score,j));continue
                order.append(-j);covered.update(desc[-j][0])
        else:raise ValueError(policy)
    # Each selected date has its own exact header charge. No row or date can enter without its cost.
    take=[];dates=set();total=0
    for i in order:
        l=lines[i];d=date(l);cost=features(l)[-1]
        if d and d not in dates:cost+=tokens('@'+d+'\n')
        if total+cost<=cap:
            total+=cost;dates.add(d);take.append(i)
    out=[lines[i] for i in sorted(take)]
    while out and tokens(pack(out))>cap:
        take.pop();out=[lines[i] for i in sorted(take)]
    return out
def build(h,name,cap,policy):
    arm=name+('_'+policy+str(cap) if cap else '_all')
    state='';hist=[];wcost=0;wsec=0;wcalls=0
    for k,cur,w in stream(h,name):
        t0=now()
        prev=unpack(state)
        chosen=choose(prev,cur,cap,policy);s=pack(chosen)
        assert unpack(s)==chosen
        n=tokens(s)
        assert not cap or n<=cap
        elapsed=now()-t0
        assert collections.Counter(chosen)<=collections.Counter(prev+cur)
        if w:wcost+=w['inputs']+w['outputs'];wcalls+=1;wsec+=w['batch_s']/w['batch_n']
        hist.append(dict(step=k,prior=sha(state),sha=sha(s),tokens=n,text_bytes=len(s.encode()),changes=state!=s,received=len(cur),added=sum((collections.Counter(chosen)-collections.Counter(prev)).values()),t_ms=1000*elapsed,state=s))
        state=s
    out=snapshot(h,arm,k,state,'dates')
    out.update(base=name,cap=cap,policy=policy,calls=wcalls,maintenance=wcost,writer_amortized_s=wsec)
    if name=='raw' and not cap:
        old=read(f'snap/{h}/raw.json')
        assert out['records']==old['records'] and plain(unpack(state))==old['memory']
    emit(f'chron/{h}/{arm}.json',hist);emit(f'snap/{h}/{arm}.json',out)
    return n,len(chosen),sum(x['t_ms'] for x in hist)/k
if __name__=='__main__':
    for h in ids(sys.argv[1]):
        for name in sys.argv[2].split(','):
            for cap in map(int,sys.argv[3].split(',')):
                for policy in (sys.argv[4].split(',') if cap else ['none']):
                    log(h,name,cap,policy,build(h,name,cap,policy))
