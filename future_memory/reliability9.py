from lib9 import *
from audit_lock import require_masks
require_masks("natural/packets.json","natural/locked.json","natural/audit_inputs.json","natural/blind_values.csv","natural/replicate_blind.csv")
def match(src,key):
    a=rows('natural/'+src+'.csv');b=rows('natural/'+key+'.csv')
    y={i['code']:int(i['ok']) for i in b};assert len(a)==len(b)==len(y)
    return {(r['id'],r['prediction']):y[r['code']] for r in a}
def compare(U,V):
    assert U.keys()==V.keys()
    n=len(U);a=avg(U.values());b=avg(V.values());p=a*b+(1-a)*(1-b)
    s=sum(U[k]==V[k] for k in U)
    return dict(n=n,both=sum(U[k]*V[k] for k in U),first=sum(U.values()),second=sum(V.values()),agree=s,kappa=(s/n-p)/(1-p))
X=match('blind_values','value_review')
Y=match('replicate_blind','replicate_review')
assert set(Y)==set((r['id'],r['prediction']) for r in rows('results/replay_cases.csv'))
x={k:X[k] for k in X if k in Y}
print('identical values',compare(x,{k:Y[k] for k in x}))
def support(ext):
    g=rows('natural/support'+ext+'.csv');assert len(g)==144
    return {a['code']:int(a['grade']=='yes') for a in g}
u,v=support(''),support('2');print('sufficiency',compare(u,v))
a=rows('results/lang/audit_cases.csv')
V={(r['id'],r['method'],r['reader']):r for r in rows('results/replay_cases.csv') if int(r['include'])}
R=[]
for name,T in [('all',a),('agreed support',[r for r in a if u[r['code']]*v[r['code']]]),('agreed inadequate',[r for r in a if not u[r['code']]+v[r['code']]])]:
    for prompt in ['resolve','examples']:
        B=[V[t['id'],t['method'],prompt] for t in T]
        z=dict(panel=name,prompt=prompt,n=len(B),locked=sum(int(y['hit']) for y in B),reviewed=sum(Y[y['id'],y['prediction']] for y in B))
        print(z);R.append(z)
table('results/reliability.csv',R)
A=[]
for (reader,method),s in group(list(V.values()),'reader method').items():
    for panel in ['native','follow','pairs']:
        a=[r for r in s if r['panel'].startswith(panel)]
        if not a:continue
        keys=sorted(set(z['id'][:3] for z in a))
        def q(z):return Y[z['id'],z['prediction']]
        d=interval([avg(q(z)-q(V[z['id'],method,'resolve']) for z in a if z['id'].startswith(i)) for i in keys])
        A.append(dict(reader=reader,method=method,panel=panel,n=len(a),locked=sum(int(z['hit']) for z in a),review=sum(q(z) for z in a),**d))
table('results/replicate.csv',A)
dual=[(k[0][:3],k[1],k[0]) for i,k in enumerate(read('results/audit_map.json')) if u[str(i)] and v[str(i)]]
def success(m,i,role):return Y[i,V[i,m,role]['prediction']]
dif=[(j,success(m,i,'examples')-success(m,i,'resolve')) for j,m,i in dual]
clusters=sorted(set(j for j,t in dif));n=len(clusters)
z=np.array([[sum(t for j,t in dif if j==k),sum(j==k for j,t in dif)] for k in clusters])
s=np.random.default_rng(86171).integers(n,size=(10000,n));y=z[s].sum(1)
print('supported difference pp, cluster interval',100*sum(t for _,t in dif)/len(dif),100*np.percentile(y[:,0]/y[:,1],[2.5,97.5]),Counter(t for _,t in dif))
for m in ['atom','event','graph','journal']:
    print(m,'vs raw examples',interval([success(m,j,'examples')-success('raw',j,'examples') for j,s,w in V if w=='examples' and s==m and j.endswith('n')]))
