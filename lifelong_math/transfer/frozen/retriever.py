"""Query-independent records and indexes. The only query-side input is text."""
from collections import Counter
from dataclasses import dataclass
import hashlib
import math
import re
from time import perf_counter as clock

K = (1,3,5,10,20)
CAPS=(128,256,512,1000)
POLICIES=('turn','chunk96')
WORD = re.compile('[a-z0-9]+')
CONTROLS=('BM25','Prior','Window','Recent','Spread','Forward')


def terms(text):
    return WORD.findall(text.lower())


@dataclass(frozen=True, slots=True)
class Record:
    s: int
    t: int
    part: int
    parts: int
    role: str
    text: str

    @property
    def loc(self):
        return (self.s,self.t,self.part,self.parts)


def pieces(body,tok,cap=96):
    """Return exact slices of original Unicode text. Verify each candidate by re-encoding."""
    tokens = tok.encode(body,add_special_tokens=False)
    if len(tokens.ids)<=cap:
        return [body]
    ptr=0
    start=0
    spans=tokens.offsets
    out=[]
    while ptr<len(spans):
        stop=min(ptr+cap,len(spans))
        while stop>ptr:
            while stop>ptr and stop<len(spans) and spans[stop][0]<spans[stop-1][1]:
                stop-=1
            end=spans[stop][0] if stop<len(spans) else len(body)
            piece=body[start:end]
            if piece and len(tok.encode(piece,add_special_tokens=False).ids)<=cap:
                break
            stop-=1
        if stop<=ptr:
            raise ValueError('Unrepresentable character in bounded split')
        out.append(piece)
        start=end
        ptr=stop
    assert ''.join(out)==body
    return out


def records(history,policy,tok):
    assert policy in POLICIES
    for s,(date,session) in enumerate(history):
        for t,(role,text) in enumerate(session):
            parts=pieces(text,tok) if policy=='chunk96' else [text]
            for p,part in enumerate(parts):
                yield Record(s,t,p,len(parts),role,f'{date} {role}| {part}\n')


def windows(rows):
    for i,r in enumerate(rows):
        if i+1<len(rows) and rows[i+1].s==r.s:
            yield (i,i+1)
        elif i==0 or rows[i-1].s!=r.s:
            yield (i,)


class BM25:
    def __init__(self, rows, groups):
        self.groups=tuple(groups)
        self.counts=[]
        sizes=[]
        df=Counter()
        for g in self.groups:
            words=terms(''.join(rows[i].text for i in g))
            cnt=Counter(words)
            self.counts.append(cnt)
            sizes.append(len(words))
            df.update(cnt.keys())
        n=len(sizes)
        avg=sum(sizes)/max(n,1) or 1
        self.idfs={w:math.log1p((n-f+.5)/(f+.5)) for w,f in df.items()}
        self.norm=[1.5*(.25+.75*l/avg) for l in sizes]

    def score(self,question):
        query=[(w,self.idfs[w]) for w in dict.fromkeys(terms(question)) if w in self.idfs]
        scores=[]
        for counts,norm in zip(self.counts,self.norm):
            scores.append(sum(idf*(tf*2.5)/(tf+norm) for w,idf in query if (tf:=counts.get(w))))
        return scores


def prior_groups(rows):
    """On a split assistant response, add the last record of its user prompt."""
    previous=None
    for i,row in enumerate(rows):
        if not row.part:
            previous=i-1 if (i and rows[i-1].s==row.s and row.role=='assistant'
                             and rows[i-1].role=='user') else None
        yield (i,) if previous is None else (previous,i)


def expand(scores, groups):
    seen=set()
    for j in sorted(range(len(scores)),key=scores.__getitem__,reverse=True):
        for i in groups[j]:
            if i not in seen:
                seen.add(i)
                yield i


def transfer(rows,scores,forward=False):
    out=[]
    for i,row in enumerate(rows):
        prior=scores[i-1] if i and rows[i-1].s==row.s else 0.
        following=(scores[i+1] if not forward and i+1<len(scores) and rows[i+1].s==row.s else 0.)
        out.append(scores[i]+.65*max(prior,following))
    return out


class Corpus:
    def __init__(self,rows):
        self.rows=rows
        st=clock()
        self.single=BM25(rows,((i,) for i in range(len(rows))))
        self.single_time=clock()-st
        st=clock()
        self.priors=tuple(prior_groups(rows))
        self.prior_time=clock()-st
        st=clock()
        self.window=BM25(rows,windows(rows))
        self.window_time=clock()-st

    def rank(self,name,question):
        if name=='Recent':
            return list(reversed(range(len(self.rows)))),0.
        if name=='Window':
            return list(expand(self.window.score(question),self.window.groups)), self.window_time
        scores=self.single.score(question)
        if name=='Prior':
            return list(expand(scores,self.priors)), self.single_time+self.prior_time
        if name=='BM25':
            return list(expand(scores,self.single.groups)), self.single_time
        if name in ('Spread','Forward'):
            spread=transfer(self.rows,scores,name=='Forward')
            return list(expand(spread,self.single.groups)), self.single_time
        raise KeyError(name)


def prefix_trace(records,order,tok):
    """No overlong record is skipped, and no final record is truncated."""
    assert sorted(order)==list(range(len(records)))
    result={}
    text=''
    prev=0
    pending=list(CAPS)
    for j,i in enumerate(order,1):
        text += records[i].text
        if pending or j in K:
            cost=len(tok.encode(text,add_special_tokens=False).ids)
            while pending and cost>pending[0]:
                result[f't{pending.pop(0)}']=[j-1,prev]
            if j in K:
                result[f'k{j}']=[j,cost]
            prev=cost
        if not pending and j>=max(K):
            break
    for k in K:
        if k>len(order):
            result[f'k{k}']=[len(order),prev]
    for cap in pending:
        result[f't{cap}']=[len(order),prev]
    saved=max(count for count,_ in result.values())
    ranked=order[:min(saved+1,len(order))]
    payload=''.join(records[i].text for i in order[:result['t256'][0]])
    return dict(points=result, ranked=ranked, loc=[records[i].loc for i in ranked],
                t256_sha=hashlib.sha256(payload.encode()).hexdigest())
