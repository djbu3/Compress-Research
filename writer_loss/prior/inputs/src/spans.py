"""Construct retrieval units from the currently visible records alone."""
from common import *
def dates(recs):
    out=[];d=''
    for x in recs:
        m=re.match(r'^(\d{1,2} [A-Za-z]+,? \d{4})',x)
        if m:d=m[1]
        out.append(d)
    return out
def edges(x):
    d=dates(x)
    return [(i,i+1) for i in range(len(x)-1) if d[i]==d[i+1]]
def groups(x,kind):
    d=dates(x);p=0;out=[]
    while p<len(x):
        end=p+1
        while end<len(x) and d[end]==d[p]:end+=1
        if kind=='block':
            for i in range(p,end,2):out.append(tuple(range(i,min(end,i+2))))
        elif kind=='pair':
            out.extend([(p,)] if end==p+1 else [(i,i+1) for i in range(p,end-1)])
        elif kind=='window4':
            out.extend([tuple(range(i,min(i+4,end))) for i in range(p,end,2)])
        p=end
    return out
def visible(xs,g,kind):
    return (' [SEP] ' if kind=='block' else '\n').join(xs[i] for i in g)
def invindex(xs):
    # A transient index rebuilt from the exact deployed payload at load time.
    counts=[collections.Counter(words(x)) for x in xs];lengths=np.array([sum(v.values()) for v in counts])
    den=1.5*(.25+.75*lengths/max(1.,lengths.mean()))
    posting=collections.defaultdict(list)
    for i,d in enumerate(counts):
        for t,f in d.items():posting[t].append((i,2.5*f/(f+den[i])))
    mat={}
    for t,r in posting.items():
        ids,tf=zip(*r);mat[t]=(np.array(ids),np.float32(np.log(1+(len(xs)-len(r)+.5)/(len(r)+.5)))*np.array(tf,dtype='f'))
    return len(xs),mat
def lexical(index,qs):
    n,m=index;z=np.zeros((len(qs),n),'f')
    for j,q in enumerate(qs):
        for w in dict.fromkeys(words(q)):
            if w in m:
                p,s=m[w];z[j,p]+=s
    return z
def order(mat):return (-mat).argsort(axis=-1,kind='stable')
def neighbors(x,mat):
    left=np.zeros_like(mat);right=left.copy()
    for i,j in edges(x):left[:,j]=mat[:,i];right[:,i]=mat[:,j]
    return left,right
def projection(h,ms):
    qs=read(BASE/'queries'/f'conv-{h}.json')
    arms={}
    for m in ms:
        a=read(f'snap/{h}/{m}.json')
        arms[m]=dict(records=a['records'],sha=a['sha'])
    return dict(h=h,qs=qs,arms=arms)
if __name__=='__main__':
    for h in ids(sys.argv[2]):
        data=projection(h,sys.argv[3].split(','))
        emit(f'jobs/{sys.argv[1]}/{h}.json',data);log(h,len(data['qs']),len(data['arms']))
