"""Rank-only CPU baselines. No access to labels, IDs, chronology beyond visible text, or corpus files."""
from collections import Counter
from math import log
import re
import numpy as np

def tokenize(text):
    return re.findall("[a-z0-9]+", text.lower())

def order(v):
    return np.argsort(-np.asarray(v),kind='stable')

def validate(x,n):
    a=np.asarray(x)
    if a.shape!=(n,) or not np.issubdtype(a.dtype,np.integer) or not np.array_equal(np.sort(a),np.arange(n)):
        raise ValueError("Expected a permutation of every visible position, exactly once")
    return a.astype(np.int32,copy=False)

class Identity:
    def __init__(self, records):
        pass
    def rank(self, question, costs, scores):
        return order(scores)

class Coverage:
    """Greedy IDF-weighted set coverage of query words. Ties descend by BM25."""
    def __init__(self, records):
        df=Counter()
        postings={}
        for i,s in enumerate(records):
            for w in set(tokenize(s)):
                df[w]+=1
                postings.setdefault(w,[]).append(i)
        self.postings={w:(log((len(records)+1)/(n+.5)),np.asarray(postings[w])) for w,n in df.items()}

    def rank(self, question, costs, scores):
        remaining=order(scores)
        terms=[self.postings[w] for w in dict.fromkeys(tokenize(question)) if w in self.postings]
        out=[]
        while terms:
            z=np.zeros(len(scores))
            for weight,ids in terms:z[ids]+=weight
            j=z[remaining].argmax()
            i=remaining[j]
            if z[i]<=0:break
            out.append(i)
            remaining=np.delete(remaining,j)
            terms=[(weight,ids) for weight,ids in terms if i not in ids]
            if not len(remaining):break
        return out+remaining.tolist()

class LexicalFeedback:
    """Pseudo-relevance feedback. Five top TF-IDF terms from first document, 1:1 normalized BM25."""
    def __init__(self, records):
        import spans
        self.index=spans.invindex(records)
        self.exp=[]
        for s in records:
            counts=Counter(tokenize(s))
            self.exp.append(' '.join(sorted(counts,key=lambda w: -counts[w]*log((len(records)+1)/(len(self.index[1][w][0])+.5)))[:5]))
    def rank(self, question, costs, scores):
        import spans
        other=spans.lexical(self.index,[self.exp[int(scores.argmax())]])[0]
        return order(scores/max(float(scores.max()),1e-8)+other/max(float(other.max()),1e-8))

class LexicalGraph:
    """One cosine-neighbor propagation from the leading lexical seed, 1:1 normalized scoring."""
    def __init__(self, records):
        import spans
        self.index=spans.invindex(records)
        self.terms=list(map(lambda t:Counter(tokenize(t)),records))
        self.weights={}
        self.norm=np.zeros(len(records))
        for w,(idx,_) in self.index[1].items():
            v=np.array([1+log(self.terms[i][w]) for i in idx])*log((len(records)+1)/(len(idx)+.5))
            self.weights[w]=(idx,v)
            self.norm[idx]+=v*v
        self.norm=np.maximum(1e-8,np.sqrt(self.norm))
    def rank(self, question, costs, scores):
        i=int(scores.argmax())
        ret=np.zeros(len(scores))
        for w in self.terms[i]:
            idx,v=self.weights[w]
            ret[idx]+=v*v[np.searchsorted(idx,i)]
        sim=ret/(self.norm*self.norm[i])
        sim[i]=0
        z=sim+scores/max(float(scores.max()),1e-8)
        z[i]=np.inf
        return order(z)
