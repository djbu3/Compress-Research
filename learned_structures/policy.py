"""The deployment boundary. No simulator or reference imports. Compact tuples in append order."""
from collections import defaultdict
import re,zlib
def mentions(x):return re.findall(r'@([a-zA-Z]+)',x)
def tokens(x):return re.findall(r"@|[a-z]+|[0-9]+|[?.'!]",re.sub(r'@[a-zA-Z]+',' @ ',x.lower()))
def pack(rows):
    return ''.join(f'{a} {r} {b} {t} {s}\n' for a,r,b,t,s in dict.fromkeys(rows))
def unpack(state):
    return [(a,int(r) if r.isdigit() else r,b,int(t),int(s)) for a,r,b,t,s in (x.split() for x in state.splitlines())]
def payload(state):return zlib.compress(state.encode(),6)
def append(old,records):return pack(unpack(old)+list(records))
def index(facts):
    lookup=defaultdict(list)
    for f in facts:lookup[f[0],f[1],f[4]].append(f)
    return dict(lookup)
def execute(db,program):
    a,rels,t,s=program;path=[]
    for i,r in enumerate(rels):
        possible=[z for z in db.get((a,r,s if i==len(rels)-1 else 0),()) if z[3]<=t]
        if not possible:return ()
        f=max(possible,key=lambda z:z[3])
        a=f[2];path.append(f)
    return tuple(path)
def render(f):
    a,r,b,t,s=f
    return f"{('January','April')[t]} @{a} {r if isinstance(r,str) else ('mentor','partner','parent')[r]} @{b} {('confirmed','possible','denied')[s]}.\n"
def role(w):return 0 if w in ('mentor','adviser') else 1 if w in ('partner','collaborator') else 2
def handread(x):
    w=tokens(x);words=set(w);m=mentions(x)
    rel=next((role(t) for t in w if t in ('mentor','adviser','partner','collaborator')),2)
    s=2 if {'true','ruled','denied'}&words else 1 if {'possibility','hoping','tentative'}&words else 0
    if len(m)>2:
        if 'No,' in x:m=m[1:]
        elif 'Yes,' in x:m=m[::2]
        else:m=m[:2]
    body=x.split('—')[-1].lower().strip()
    rev=(' by ' in body or ' is the ' in body or ' are the ' in body or re.search(r"(?:is|are) @\w+'s",body) is not None)
    if rel==2:
        v=any(k in body for k in ['son','daughter','child'])
        rev=bool(v) ^ (' of ' in body)
        if 'calls' in body or 'call ' in body:rev=v
    return m[int(rev)],rel,m[1-int(rev)],s
def handquery(x):
    w=tokens(x)
    roles=[role(t) for t in w if t in ('mentor','partner','parent','adviser','collaborator')]
    if 'of' in w:roles.reverse()
    return mentions(x)[0],tuple(roles),int('april' in w),2 if set(w)&{'ruled','excluded','rejected'} else 1 if set(w)&{'considered','possible','possibly'} else 0
class Rules:
    def write(self,texts):return [handread(x) for x in texts]
    def ask(self,texts):return [handquery(x) for x in texts]
