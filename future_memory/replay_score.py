from scoring import *
def main():
    c=read('results/inference.json.gz')
    if Path('cache2').exists():
        dump('results/replay.json.gz',{str(f.relative_to('cache2').with_suffix('')):read(f) for f in sorted(Path('cache2').glob('*/*.json'))})
    u=read('results/replay.json.gz')
    g=read('natural/locked.json');w=read('writers.json');p=read('prompts2.json')
    print(Counter(x['finish'] for x in u.values()))
    used=set();A=[];D=[]
    for i,r in read('incoming.json').items():
        key=r['prefix']
        views=variants(w[key]);gold=g[i]
        for m in ['atom','event','journal','graph']:
            views[m]=c[m+'/'+key]['text']
            if key.endswith('f'):
                j=i[:3]+'n';k='again_'+m+'/'+key
                z=u[k];used.add(k)
                past=c[m+'/'+j]['text'];extra='\n'.join(w[key][len(w[j]):])
                assert p[m] in z['prompt'] and 'Prior memory\n'+past+'\nNew dialogue\n'+extra in z['prompt']
                views['again_'+m]=z['text']
        for m,v in views.items():
            for role in ('resolve','examples'):
                k=role+'/'+i+'_'+m
                if k in u:used.add(k);z=u[k]
                else:z=c[k]
                text='\n'.join([v]+r['extra']);b=text.encode()
                assert p[role] in z['prompt'] and 'Earlier memory\n'+text+'\nIncoming turn\n'+r['turn'] in z['prompt']
                again=m.startswith('again_')
                work=[u[m+'/'+key],c[m[6:]+'/'+i[:3]+'n']] if again else ([c[m+'/'+key]] if m+'/'+key in c else [])
                A.append(dict(id=i,panel=gold['panel'],include=gold['include'],reader=role,method=m,hit=int(norm(z['text']) in gold['accept']),
                     gold=gold['target'],prediction=z['text'],bytes=len(b),zlib=len(zlib.compress(b,9)),tokens=cost(b),
                     writer_in=sum(a['inputs'] for a in work),writer_out=sum(a['outputs'] for a in work),
                     reader_in=z['inputs'],reader_out=z['outputs']))
    assert used==set(u)
    for k,z in u.items():assert z['sha']==hashx(z['prompt']) and z['inputs']==cost(z['prompt'].encode())
    table('results/replay_cases.csv',A)
    for (reader,m),a in group([x for x in A if x['include']],'reader method').items():
        def hits(panel):
            return sum(x['hit'] for x in a if x['panel']==panel) if any(x['panel']==panel for x in a) else None
        pairs=[x for x in a if x['panel']=='pairs']
        follow=[x for x in a if x['panel'].startswith('follow')]
        D.append(dict(reader=reader,method=m,native=hits('native'),first=hits('follow1'),second=hits('follow2'),world=hits('pairs'),
                both=sum(all(z['hit'] for z in pairs if z['id'][:3]==i) for i in set(z['id'][:3] for z in pairs)) if pairs else None,
                **means(follow,'bytes zlib tokens writer_in writer_out reader_in reader_out')))
    table('results/replay_summary.csv',D)
    for d in D:print(*(d[k] for k in 'method reader native first second both'.split()))
    pairs=[]
    H={(x['id'],x['reader'],x['method']):x['hit'] for x in A if x['include']}
    for m in ['raw','recent','long','cues','atom','event','graph','journal']:
        for task,old,new in [('reader',('resolve',m),('examples',m))]+([(r,(r,m),(r,'again_'+m)) for r in ['examples','resolve']] if m in ['atom','event','graph','journal'] else []):
            for section in (['native','follow','pairs'] if task=='reader' else ['follow']):
                ix=[i for i in g if g[i]['include'] and g[i]['panel'].startswith(section)]
                dif=[avg(H[i,*new]-H[i,*old] for i in ix if i.startswith(j)) for j in sorted(set(i[:3] for i in ix))]
                pairs.append(dict(intervention=task,section=section,writer=m,n=len(dif),**interval(dif)))
    table('results/replay_delta.csv',pairs)
    table('results/replay_cost.csv',[dict(stage=k,n=len(a),inputs=sum(x['inputs'] for x in a),outputs=sum(x['outputs'] for x in a),elapsed=sum(x['batch_s']/x['batch_n'] for x in a))
            for k in sorted(set(t.split('/')[0] for t in u)) for a in [[z for t,z in u.items() if t.startswith(k+'/')]]])
if __name__=='__main__':main()
