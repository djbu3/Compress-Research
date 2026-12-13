"""Deployment: take text frames or late notices, no generator or ledger."""
import json
def bins(o):return int(o.conf>=.8),int(o.track),int(o.disagree)
def cell(o):return ''.join(str(k) for k in bins(o))
def action(key,o,table):
    if key in ('raw','both','factor','defer'):return key
    if key=='always':return 'plain'
    if key in ('map','packed','wait1','wait2','wait3'):return 'map'
    if key=='confidence':return 'map' if o.conf<.8 else 'plain'
    if key=='channel':return 'map' if o.track else 'plain'
    if key=='conflict':return 'map' if o.disagree else 'plain'
    if key=='simple':return 'map' if o.track and o.conf<.8 else 'plain'
    if key=='gap':return 'map' if '[gap]' in o.text else 'plain'
    if key=='gap_only':return 'map' if '[gap]' in o.text else 'plain'
    if key=='error':return 'map' if table[cell(o)][0]>.22 else 'plain'
    if key.startswith('learn'):return 'map' if table[cell(o)][1]>int(key[5:])/100 else 'plain'
    raise ValueError(key)
def ser(rows,pack):return json.dumps([rows,pack],separators=(',',':'),ensure_ascii=False).encode()
def rawfields(o):
    return [o.x,o.y,o.kind,o.month,o.sign,o.guess,o.key,o.track,o.conf,o.disagree,o.text]
def fact(o):return [o.x,o.y,o.kind,o.month,o.sign,o.guess]
def start(obs,key,table=None):
    rows=[];mask=0
    for i,o in enumerate(obs):
        s=action(key,o,table)
        if key=='packed':mask|=o.key<<i;rows.append(fact(o));continue
        if s in ('raw','factor','both','defer'):
            # Retaining every frame, or a lossless run-length representation.
            rows.append([s,[rawfields(o)]*(1 if s=='factor' else o.copies),o.copies,[],fact(o) if s=='both' else None])
        elif s=='map':rows.append(fact(o)+[o.key])
        else:rows.append(fact(o))
    return ser(rows,mask.to_bytes((len(rows)+7)//8,'little').hex() if key=='packed' else '')
def fromraw(r):
    z=r[1][0][:6]
    for kind,x in r[3]:z[5]=int(z[1]==x) if kind=='name' else x^r[1][0][6]
    return z
def step(blob,key,t,packets):
    rows,code=json.loads(blob)
    mask=int.from_bytes(bytes.fromhex(code),'little')
    for j,kind,val in packets:
        r=rows[j]
        if len(r)==5:
            r[3].append([kind,val])
            if key=='both':r[4]=fromraw(r)
            if key=='defer':rows[j]=fromraw(r)
        else:
            if kind=='name':r[5]=int(val==r[1])
            elif code:r[5]=val^((mask>>j)&1)
            elif len(r)==7:
                r[5]=val^r[6]
                rows[j]=r[:6]
    if key.startswith('wait') and t==int(key[-1]) or t==4:
        if key=='defer':rows=[fromraw(r) if len(r)==5 else r for r in rows]
        elif key not in ('both','raw','factor'):rows=[r[:6] for r in rows];code=''
    return ser(rows,code)
def materialize(blob):
    out=[]
    for r in json.loads(blob)[0]:
        if len(r)==5:r=r[4] or fromraw(r)
        a,b,k,t,s,y=r[:6]
        out.append((a,b,k,t,s) if y==0 else (b,a,k,t,s) if y==1 else None)
    return out
def retrieve(blob,requests):
    # Rebuild only from retained data. Unknown or conflicting matches abstain.
    idx={}
    for f in materialize(blob):
        if f is not None:
            k=f[0],f[2];idx[k]=None if k in idx else f
    answers=[]
    for a,roles in requests:
        p=[]
        for r in roles:
            edge=idx.get((a,r))
            if edge is None:p=[];break
            p.append(edge);a=edge[1]
        answers.append(p)
    return answers
