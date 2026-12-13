"""Post-hoc development diagnostics, evaluation data are never read."""
from collections import Counter
import csv, json, itertools, hashlib, statistics
from pathlib import Path
from tokenizers import Tokenizer
tok=Tokenizer.from_file("tokenizer.json")
def read(path):return json.loads(Path(path).read_text())
def csvrows(path):
    with open(path,newline='') as f:return list(csv.DictReader(f))
def stats(rows):
    calls=[c for d in rows for c in d['calls']]
    return {k:dict(calls=len(x),new=sum(not c['shared'] for c in x),inputs=sum(c['in_tokens'] for c in x),outputs=sum(c['out_tokens'] for c in x),submitted_tokens=sum(c['in_tokens']+c['out_tokens'] for c in x if not c['shared']),sum_request_seconds=sum(c['seconds'] for c in x)) for k in ['total','audit','additional','joint','direct','revision'] if (x:=[c for c in calls if k in ['total',c['kind']]])}
def clinical(rows):
    errors=Counter(e.split(':')[0] for d in rows for e in d['errors'])
    candidates=[(d,k,v) for d in rows for k,v in d.get('judgments',{}).items()]
    same=[v for d,k,v in candidates if [d['pool'][k]['text']]==[d['facts'][i]['text'] for i in d['pool'][k]['claimed']]]
    return dict(errors=errors,unknown=sum(v is None or 'U' in ''.join(v) for _,_,v in candidates),
           log_problem_updates=sum(bool(d['errors']) for d in rows),audited=len(candidates),identity=len(same),
           status=Counter(''.join(v) if v else 'None' for v in same),null=sum(v is None for _,_,v in candidates),
           rejected_self=sum(v is not None and v[2]!='Y' for v in same),inconsistent_self=sum(v is not None and v[0]!=v[1] for v in same),
           partial_missing=sum(len(d.get('continuation',d.get('final',{})).get('omitted',[])) for d in rows),
           nominal_missing=sum(len(d.get('final',{}).get('omitted',[])) for d in rows),
           any_error=sum(bool(c['error']) for d in rows for c in d['calls']))
def pilot(root):
    rows=[read(p) for p in sorted(Path(root,'conv-41').glob('*/*.json'))]
    assert len(rows)==24
    assert all(len(tok.encode(d['memory']).ids)==d['tokens'] and len(d['memory'].encode())==d['bytes'] and (d['track']!='B' or d['tokens']<=1000) for d in rows)
    return rows
failed=pilot('pilot_format_failure/pilot'); repeat=pilot('pilot')
print('failed',stats(failed),clinical(failed)); print('repeat',stats(repeat),clinical(repeat))
for a in ['JS','C2']:
    for t in ('B','F'):
        print(a,t,clinical([d for d in repeat if d['arm']==a and d['track']==t]))
V=[f'V{i}' for i in range(4)]
vdata={}
methods=['JS','JG','S2','D2','C2']
logs={m:[] for m in methods}
gold={tuple(v):read('expert/labels.json')[k] for k,v in read('expert/key.json').items()}
assess=[]
def confusions(data):
    d=[r for r in data if 'U' not in ''.join(r[2][:3])]
    pos=[r for r in d if set(''.join(r[2][:3]))=={'Y'}]
    neg=[r for r in d if r not in pos]
    output=dict(n=len(data),definite=len(d),invalid=len(neg),valid=len(pos),judged=sum(r[3] for r in d),selected=sum(r[4] for r in d),
      selected_unsupported=sum(r[4] and r[2][0]=='N' for r in d),bad_accepted=sum(len(r[0])==len(r[1]) for r in neg),valid_rejected=sum(len(r[0])!=len(r[1]) for r in pos))
    for ids,edges,(g,s,r,_),audited,selected,j,k,cv in d:
        for dim,x,y in zip('GSR',[g,s,r],j or ['','','']):
            if audited:
                output['diff_'+dim]=output.get('diff_'+dim,0)+sum(u!=v for u,v in zip(x,y))
        for i,t,u in zip(ids,s,r):
            expected=g+t+u=='YYY'
            actual=i in edges
            name='TP' if expected and actual else 'FP' if actual else 'FN' if expected else 'TN'
            output[name]=output.get(name,0)+1
            if selected:output['sel_'+name]=output.get('sel_'+name,0)+1
    return output
for cv in ('conv-26','conv-30','conv-41'):
    for s in range(1,4):
        filename=f'{s:03}.json'
        o=read(f'verifier/{cv}/{filename}')
        folder='pilot' if cv=='conv-41' else 'dev'
        assert o['src']==f'{folder}/{cv}/JS_B/{filename}'
        base=read(o['src']);vdata[cv,s]=o
        assert o['V3']==base['final']
        for i in o['reference']:
            for v in V:
                b=o[v];j=(o['reference'] if v=='V0' else base['judgments'] if v=='V3' else {}).get(i)
                assess.append((v,(base['pool'][i]['claimed'],b['edges'].get(i,[]),gold[cv,s,i],j is not None,i in b['selected'],j,i,(cv,s))))
        for m in methods:
            d=base if m=='JS' else read(f'paired/{cv}/{m}_B/{filename}')
            assert base['previous_hash']==d['previous_hash'] and base['facts']==d['facts']
            assert all(d['pool'][i]['hash']==h['hash'] and d['pool'][i]['claimed']==h['claimed'] for i,h in base['pool'].items())
            assert len(tok.encode(d['memory']).ids)==d['tokens']<=1000
            if m in ['S2','D2','C2']:
                assert d['initial']['prices']==base['initial']['prices']
                assert sum(c['kind']=='additional' for c in d['calls'])==1
            logs[m].append(d)
for v in V:
    cs=[c for c in csvrows('verification_cost.csv') if c['policy']==v]
    print(v,'costs',{key:sum(float(r[key]) for r in cs) for key in ('calls','input','output','request_s','tokens','missed')})
    print(v,'all',confusions([r for vv,r in assess if vv==v]))
    print(v,'pilot',confusions([r for vv,r in assess if vv==v and r[-1][0]=='conv-41']))
for s in (1,2,3):
    relevant=[r for v,r in assess if v=='V3' and r[-1]==('conv-41',s) and r[3]]
    print(s,'audited pilot',confusions(relevant))
print('signatures_ms',1000*sum(v['signature_seconds'] for v in vdata.values()))
print('identical closed',(sum(set(a['identical_closed_pool']['selected'])==set(b['final']['selected']) for a,b in zip(logs['JG'],logs['JS']))))
for a,b in itertools.combinations(methods[2:],2):
    print(a,b,'same ordered groups',sum(x['groups']==y['groups'] for x,y in zip(logs[a],logs[b])))
def report(gs):
    return sum(len(d['final']['omitted']) for d in gs), sum(d['tokens'] for d in gs)
for arm,group in logs.items():
    print(arm,stats(group))
    print('total',report(group),'per conv',[report(group[i:i+3]) for i in (0,3,6)], 'selected',sum(i.startswith('t') for d in group for i in d['final']['selected']),'n_audited',sum(len(d['audit_ids']) for d in group),'compared to JS',[(len(d['final']['omitted'])-len(b['final']['omitted']),d['tokens']-b['tokens']) for d,b in zip(group,logs['JS'])])
    print('total_solver_ms',1000*sum(d[k]['seconds'] for d in group for k in ('provisional','initial','final') if k in d),'total_group_ms',1000*sum(d.get('group_seconds',0) for d in group))
print('dense')
base=logs['JS'][6]; d=vdata['conv-41',1]
for k,j in d['dense'].items():
    claims=base['pool'][k]['claimed']
    dense=[i for i,s,r in zip(base['facts'],j[1],j[2]) if j[0]+s+r=='YYY']
    print(k,claims,d['V0']['edges'].get(k,[]),dense)
print('input IDs equal candidate positions',sum(f['turn']==int(i[1:]) for d in logs['JS'] for i,f in d['facts'].items() if i.startswith('n')),sum(i.startswith('n') for d in logs['JS'] for i in d['facts']))
for cv in ('conv-26','conv-30','conv-41'):
    print(cv,Counter(r[2][0] for v,r in assess if v=='V3' and r[-1][0]==cv and r[6].startswith('n')))
for d in sorted([d for d in repeat if d['arm'] in ('C2','JS')],key=lambda x:(x['arm'],x['track'],x['session'])):
    print(d['arm'],d['track'],d['session'],len(d['facts']),len(d['judgments']),len(d.get('continuation',d['final'])['omitted']),d['errors'],sum('U' in ''.join(v) for v in d['judgments'].values()))
for rows_ in (failed,repeat):
    unique=[];all_batches=[]
    for d in rows_:
        ids=list(d.get('judgments',{}))
        audit=[c for c in d['calls'] if c['kind']=='audit']
        for c in audit:
            n=len(json.loads(c['prompt'].splitlines()[-1]))
            j=ids[:n];ids=ids[n:]
            if not c['shared']:unique.append(dict(d,judgments={i:d['judgments'][i] for i in j}))
            all_batches.append((n,all(d['judgments'][i] is None for i in j),c['shared']))
        assert not ids
    print('unique judgments',{k:v for k,v in clinical(unique).items() if k in {'unknown','audited','identity','status','null','rejected_self','inconsistent_self'}},'batches',all_batches)
for m in methods:
    d=logs[m]
    compare=[(len(g['final']['omitted'])-len(b['final']['omitted']),g['tokens']-b['tokens']) for g,b in zip(d,logs['JS'])]
    print(m,'vs JS missed and tokens',[(sum(r[i]<0 for r in compare),sum(r[i]==0 for r in compare),sum(r[i]>0 for r in compare)) for i in (0,1)])
    print(m,'tokens total including shared joint',16847+sum(c['in_tokens']+c['out_tokens'] for row in d for c in row['calls'] if c['kind']!='joint'))
    print(m,'same audit IDs vs JS',sum(x['audit_ids']==y['audit_ids'] for x,y in zip(d,logs['JS'])),'identical audit raw labels',sum(x['judgments']==y['judgments'] for x,y in zip(d,logs['JS'])))
print('pilot examples')
src=read('inputs/conv-41.json')[:3]
for session,turn,arm,phrase in [
    (1,2,'JS_B','John returned from a family road trip yesterday.'),
    (2,25,'B1_F','Maria made peach cobbler recently.'),
    (3,7,'C2_B','John and the group are brainstorming initiatives to provide education, mentorship, job training, and resume building for underserved communities.'),
    (1,13,'C2_B','John feels involved in school improvements.'),
    (2,1,'JS_B','Maria donated her old car to a homeless shelter she volunteers at on 22 December, 2022'),
    (3,11,'B2_B','expressing stress and uncertainty about his future path.')]:
    mem=read(f'pilot/conv-41/{arm}/{session:03}.json')['memory']
    print(arm,src[session-1]['turns'][turn-1],phrase)
    assert phrase in mem
print('explicit online invalid comparison')
for p in ['V0','V3']:
    chosen=[r for v,r in assess if v==p and r[3] and 'U' not in ''.join(r[2][:3])]
    print(p,'candidate count',len(chosen),'edge count',sum(len(r[0]) for r in chosen),
        'all differ',sum(r[2][:3]!=r[5] for r in chosen))
    sel=[r for r in chosen if r[-1][0]=='conv-41']
    print(p,'pilot candidate count',len(sel),'edge count',sum(len(r[0]) for r in sel),
        'all differ',sum(r[2][:3]!=r[5] for r in sel))
    print('per session audit lengths',[sum(len(r[0]) for r in sel if r[-1][1]==s) for s in range(1,4)])
    print('selected unsupported by session',[(r[-1],r[6]) for r in sel if r[2][0]=='N' and r[4]])
for o in vdata.values():
    assert len(o['reference'])==sum(c['stage']>0 for c in read(o['src'])['pool'].values())
print('measurement totals',sum(len(d['facts']) for d in logs['JS']),sum(len(d['pool'][k]['claimed']) for d in logs['JS'] for k in d['audit_ids']))
print('V0→3 request reduction',1-16/25,'token reduction',1-26712/36491,'v0→v3 missed diff',43-26)
print('pilot early QA error counts',[(r['arm'],r['track'],r['errors']) for r in csvrows('qa/pilot/early_s03/scores.csv')])
print('JG JS same audit prompts vs raw outputs')
for a,b in zip(logs['JS'],logs['JG']):
    get=lambda d:[c['prompt_sha256'] for c in d['calls'] if c['kind']=='audit']
    print(a['conv'],a['session'],get(a)==get(b),a['judgments']==b['judgments'])
for a,b in itertools.combinations(methods[2:],2):
    print(a,b,'row omissions and stored token deltas by conversation')
    for i in (0,3,6):
        print([x-y for x,y in zip(report(logs[a][i:i+3]),report(logs[b][i:i+3]))])
print('per-case incident counts')
for v in ('V0','V3'):
    definite=[r for vv,r in assess if vv==v and 'U' not in ''.join(r[2][:3])]
    print(v,'selected transitions',sum(r[4] for r in definite),'valid selections',sum(r[4] and set(''.join(r[2][:3]))=={'Y'} for r in definite))
    print('among atoms G=N',sum(r[2][0]=='N' and r[6].startswith('n') for r in definite))
    print('selected bad cases despite partial credit',sum(r[4] and r[2][0]=='N' and len(r[0])!=len(r[1]) for r in definite))
print('shared clock runs',[(p,Path(p).read_text().splitlines()[-1 if 'verifier' not in p else 0]) for p in ['pilot.log','pilot_format_failure/pilot.log','paired41.log','paired_dev.log','verifier41.log','verifier_dev.log']])
for root in ('pilot','pilot_format_failure'):
    mf=read(root+'/config/prompt_manifest.json' if root=='pilot' else root+'/prompt_manifest.json')
    for n,e in mf.items():
        assert hashlib.sha256(e['text'].encode()).hexdigest()==e['sha256']
    print(root,{n:e['sha256'] for n,e in mf.items()})
for track in ('B','F'):
    for arm in ('B1','B2','JS','C2'):
        ds=sorted((x for x in repeat if x['track']==track and x['arm']==arm),key=lambda x:x['session'])
        p=next(r for r in csvrows('pilot/method_summary.csv') if r['arm']==arm and r['track']==track)
        q=next(r for r in csvrows('qa/pilot/early_s03/scores.csv') if r['arm']==arm and r['track']==track)
        f=next(r for r in csvrows('blind/pilot/summary.csv') if r['arm']==arm and r['track']==track)
        frows=[r for r in csvrows('blind/pilot/fact_audit.csv') if r['arm']==arm and r['track']==track]
        for d in ds:
           rr=[r for r in frows if r['session']==str(d['session'])]
           assert len(rr)==[27,70,103][d['session']-1] and all(t['memory_sha256']==d['memory_hash'] for t in rr)
        assert int(f['retention_positive'])==sum(r['label']=='E' and r['session']=='3' for r in frows)
        print(arm,track, [d['tokens'] for d in ds],ds[-1]['bytes'],[sum(r['label']=='E' and r['session']==str(s) for r in frows) for s in range(1,4)],f['acquisition_positive'],f['conditional_positive'],f['conditional_n'],f['claim_N'],round(float(q['qa14'])*100,2),sum(int(p[n]) for n in ('gen_in_tokens','gen_out_tokens')),sum(int(p[n]) for n in ('verify_in_tokens','verify_out_tokens')),p['p50'],p['p95'])
for ev in ('V0','V3'):
    print(ev,'V reference',next(r for r in csvrows('verifier/metrics.csv') if r['policy']==ev))
for r in csvrows('expert/metrics.csv'):
    check=confusions([row for v,row in assess if v==r['policy']])
    assert all(check.get(a,0)==int(r[b]) for a,b in {'bad_accepted':'invalid_admitted','invalid':'invalid','definite':'n','selected':'selected','selected_unsupported':'unsupported_selected','TP':'tp','FP':'fp','TN':'tn','FN':'fn'}.items())
    print(r['policy'],'bad accept CI',*[round(float(r[k])*100,1) for k in ('bad_accept_lo','bad_accept_hi')])
for p in logs:
    print(p,'bad merge IDs',[(d['conv'],d['session'],d['errors']) for d in logs[p] if d['errors']])
for p in [d for d in repeat if d['track']=='B' and d['session']==3 and d['arm'].startswith('B')]:
    assert 'December' not in p['memory'] and 'Jan' in p['memory']
print('fully identical F', [read(f'pilot/conv-41/B1_F/{k:03}.json')['memory']==read(f'pilot/conv-41/B2_F/{k:03}.json')['memory'] for k in range(1,4)])
for p in [logs['JS'][i] for i in (6,7,8)]:
    print('session',p['session'],'self identity',clinical([p]))
print('dense cost',[(r['kind'],r['in_tokens'],r['out_tokens'],r['seconds']) for r in vdata['conv-41',1]['calls']])
for s,t in ((2,15),(3,5),(3,7),(3,14)):
    print(src[s-1]['turns'][t-1])
for n in ['JS','JG','S2','D2','C2']:
    choices=logs[n]
    costs=sum(c['in_tokens']+c['out_tokens'] for d in choices for c in d['calls'] if c['kind']!='joint')+16847
    print(n,'extra maint vs JS',costs-43559,'fewer serialized tokens',4213-report(choices)[1])
print('repeat total, failed total',*[sum(c['in_tokens']+c['out_tokens'] for d in r for c in d['calls']) for r in (repeat,failed)])
print('conv41 S1 local edges',sum(len(c['claimed']) for c in logs['JS'][6]['pool'].values() if c['stage']),'merge claims',sum(len(c['claimed']) for i,c in logs['JS'][6]['pool'].items() if i.startswith('c')))
print('direct documentation',sum(float(r['in_tokens'])+float(r['out_tokens']) for r in csvrows('qa/pilot/early_s03/scores.csv')))
print('timing of independent audit and proposals (no GPU here)',statistics.mean(len(d['final']['omitted']) for d in logs['JS']))
for name in ('expert','verifier'):
    for r in csvrows(name+'/metrics.csv'):
        print(name,r['policy'],'edge PPV',int(r['tp']),int(r['tp'])+int(r['fp']),'edge FPR',int(r['fp']),int(r['fp'])+int(r['tn']))
print('final manuscript cross-check')
for cv in ('conv-26','conv-30','conv-41'):
    assert all((r['session']<=3 and r['conv']==cv) for n in methods for r in logs[n] if r['conv']==cv)
assert len(gold)==173 and sum(len(x[1]) for x in gold.values())==218
alle=[r for v,r in assess if v=='V3' and r[6].startswith('n')]
assert Counter(r[2][0] for r in alle)=={'Y':51,'N':82,'U':6}
for s in range(1,4):
    data=[r for v,r in assess if v=='V3' and r[-1]==('conv-41',s) and r[3]]
    x=confusions(data)
    print(s,'correct+incorrect edges',x.get('TP',0)+x.get('FP',0))
assert not any(c.get('error') for m in methods for x in logs[m] for c in x['calls'])
assert all(x['tokens']==y['identical_closed_pool']['tokens'] and set(x['final']['omitted'])==set(y['identical_closed_pool']['omitted']) for x,y in zip(logs['JS'],logs['JG']))
assert all(d['provisional']['full_tokens']<=1000 for d in repeat if 'provisional' in d and d['track']=='B')
assert [c['max_tokens'] for d in repeat for c in d['calls'] if c['error']]==[420]
print('all numerical checks passed')
