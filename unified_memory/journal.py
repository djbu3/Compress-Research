"""Deterministic delivery and update rules. No gold labels or benchmark dependencies."""
import re
def refs(s):
    return sorted(set(int(i) for z in re.findall(r'\[([0-9 ,]+)\]',s) for i in re.findall('[0-9]+',z)))
def response(s):
    line=s.strip().strip('`').splitlines()
    p=line[0].strip().split('|') if len(line)==1 else []
    if len(p)!=4:return ['INVALID','','',[]]
    op,old,new,proof=[x.strip() for x in p]
    op=op.upper()
    if op not in ('READ','EDIT','MISS','ASK'):op='INVALID'
    cites=[int(x) for x in re.findall(r'\d+',proof)]
    def clean(x):return '' if x in ('-','–','—','?','') else x
    return [op,clean(old),clean(new),cites]
def normkey(v):return ' '.join(re.findall(r'\w+',v.casefold()))
def change(log,answer,visible,incoming):
    op,old,new,cites=answer
    if op!='EDIT':return None,'defer' if op=='ASK' else 'pass'
    if not (old and new and cites) or normkey(old)==normkey(new):return None,'invalid'
    if not set(cites)<=set(refs(visible)):return None,'dangling'
    idx=sorted(set(cites));superseded={z[4] for z in log if z[4]>=0}
    matches=[j for j,z in enumerate(log) if z[0]==idx and normkey(z[2])==normkey(old) and j not in superseded]
    if len(matches)>1:return None,'collision'
    if not matches and any(z[0]==idx and normkey(old) in (normkey(z[1]),normkey(z[2])) for z in log):return None,'stale'
    return [idx,old,new,incoming,matches[-1] if matches else -1],'commit'
def deliver(text,obs,patch,policy):
    h=max(refs(text),default=-1)+1
    v=text
    if policy in ['append','both']:v+='\n['+str(h)+'] '+obs
    if policy in ['patch','both'] and patch:
        ids,old,new,_,_=patch
        v+='\n['+str(h)+'] Requested change to '+','.join(map(str,ids))+': '+old+' -> '+new
    return v
def make_post(first,contexts,lookup,questions):
    import hashlib
    calls={};mapping=[]
    for i,qs in questions.items():
        for method in ['raw','event','versions','unified']:
            k=lookup[i][method]
            t,obs=contexts[k].removeprefix('Earlier memory\n').rsplit('\nNew request\n',1)
            patch,status=change([],response(first(k)),t,obs)
            for p in ['append','patch','both']:
                view=deliver(t,obs,patch,p)
                for role,query in zip(['old','new'],qs,strict=True):
                    msg='Earlier memory\n'+view+'\nNew request\n'+query
                    name=hashlib.sha256(msg.encode()).hexdigest()[:22]
                    assert calls.setdefault(name,msg)==msg
                    mapping.append(dict(id=i,method=method,policy=p,query=role,key=name,accepted=int(bool(patch))))
    return calls,mapping
