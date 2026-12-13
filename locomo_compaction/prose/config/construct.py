"""One transition. No QA, ledger or old dialogue arguments or retrieval."""
import json, re, time, math, itertools
from common import count,sha
from optimize import solve, pack
import prompts as P
import signatures

def read(d,errors):
    if d.get('error'):
        errors.append('generation:'+d['error']);return None
    try:return json.loads(re.sub(r'^```(?:json)?\s*|\s*```$','',d['text'].strip()))
    except Exception:
        errors.append('parse:'+d['kind']);return None

def date(session):return session['date'].split(' on ')[-1]
def line(turn):return turn['speaker']+'| '+re.sub(r'\s+',' ',turn['text']).strip()
def allowed(prev,session):
    assert set(session)=={'session','date','turns'} and all(set(t)=={'text','dia_id','speaker'} for t in session['turns'])
    old='\n'.join(f'{i} {s}' for i,s in enumerate(prev.splitlines(),1))
    turns='\n'.join(f'{i} {line(t)}' for i,t in enumerate(session['turns'],1))
    return f'\nPREVIOUS MEMORY (numbered)\n{old}\nCURRENT REPORT DATE {date(session)}\nCURRENT TURNS\n{turns}'
def valid(s):return type(s)==str and 2<len(s.strip())<1500 and len(s.splitlines())==1 and '\n' not in s
def fallback(prev,session,cap,log,indices=None):
    result=prev
    log['source_fallback']=[]
    for i,t in enumerate(session['turns'],1):
        if indices is not None and i not in indices:continue
        extra=date(session)+' '+line(t)+'\n'
        if cap is None or count(result+extra)<=cap:
            result+=extra;log['source_fallback'].append(t['dia_id'])
    log['missed_acquisition']=not log['source_fallback']
    return result
def direct(arm,cap,prev,session,call,log):
    prompt=P.DIRECT+'\n'+((P.HARD.replace('1000','1500').replace('800-900','1250-1350') if cap==1500 else P.HARD) if cap else P.FULL)+allowed(prev,session)
    if prev and cap==1000:prompt=P.DIRECT+'\n'+P.HISTORY+allowed(prev,session)+'\nRemember to write history FIRST, then today.'
    if arm=='B1s' and prev and cap==1000:
        prompt=P.DIRECT+'\n'+P.SHORT+allowed(prev,session)+'\nCondense history FIRST, then today. Keep dates and use short entries.'
    if arm=='B1p' and prev and cap==1000:
        prompt=P.DIRECT+'\n'+P.PROSE+allowed(prev,session)+'\nWrite the two-paragraph digest of earlier history and current events. Maximum 250 words.'
    log['proposals']=[]
    for k in range(1+(arm=='B2')):
        out=call(prompt,1580 if cap else 1800,'direct' if not k else 'revision')
        issues=[];obj=read(out,issues); proposal=''
        try:
            if arm=='B1p' and prev and cap==1000:
                obj=dict(history=[obj['history']],records=[obj['today']])
            records=obj['records'];remove=obj.get('remove',[])
            assert isinstance(records,list) and records and all(valid(s) for s in records)
            assert isinstance(remove,list) and (not cap or not remove)
            assert all(type(i)==int and 1<=i<=len(prev.splitlines()) for i in remove)
            if prev and cap==1000:
                history=obj['history']
                assert isinstance(history,list) and history and all(valid(s) or (arm=='B1p' and type(s)==str and 1500<=len(s)<5000 and len(s.splitlines())==1) for s in history)
                records=history+records
            retained=[] if cap else [s for i,s in enumerate(prev.splitlines(),1) if i not in remove]
            proposal=''.join(s.strip()+'\n' for s in retained+records)
            if cap and count(proposal)>cap:issues.append('over_cap')
        except (KeyError,AssertionError,TypeError,AttributeError):issues.append('schema')
        info=dict(tokens=count(proposal),issues=issues);log['proposals'].append(info)
        prompt+='\n'+P.REVISE+'\n'+out['text']+'\n'+json.dumps(info)
    if issues:
        log['errors'].extend(issues);return fallback(prev,session,cap,log)
    return proposal

def make_pool(prev,session,obj,log):
    facts={};pool={};errors=log['errors']
    def add(cid,s,claims,stage):
        pool[cid]=dict(text=s,claimed=claims,stage=stage,cost=count(s+'\n'),hash=sha(s))
    for n,s in enumerate(prev.splitlines(),1):
        fid=f'h{n}';facts[fid]=dict(text=s,source=fid,origin='history',evidence=s)
        add(fid,s,[fid],0)
    if not (isinstance(obj,dict) and type(obj.get('atoms'))==list and 1<=len(obj['atoms'])<=24):
        errors.append('missing_or_invalid_atoms');return None
    for i,pair in enumerate(obj['atoms'],1):
        if not (type(pair)==list and len(pair)==2 and type(pair[0])==int and 1<=pair[0]<=len(session['turns']) and valid(pair[1])):
            errors.append('invalid_atom_or_turn:'+str(i));return None
        t=pair[0];turn=session['turns'][t-1]
        s=date(session)+' '+pair[1].strip()
        fid=f'n{i}'
        context='\n'.join(f'{j} {line(session["turns"][j-1])}' for j in range(max(1,t-1),t+1))
        facts[fid]=dict(text=s,origin='current',source=turn['dia_id'],turn=t,span=turn['text'],evidence=date(session)+'\n'+context)
        add(fid,s,[fid],1)
    merges=obj.get('merges')
    if not isinstance(merges,list):errors.append('bad_merges');merges=[]
    if len(merges)>8:errors.append('merge_limit')
    for i,m in enumerate(merges[:8],1):
        if not (type(m)==list and len(m)==2 and type(m[0])==list and 2<=len(m[0])<=6 and valid(m[1])
                and all(type(j)==int and f'n{j}' in facts for j in m[0]) and len(set(m[0]))==len(m[0])):
            errors.append('bad_merge:'+str(i));continue
        add('c'+str(i),date(session)+' '+m[1].strip(),['n'+str(j) for j in m[0]],1)
    return facts,pool,add

def screen(facts,pool,log):
    t=time.perf_counter();edges={}
    for i,c in pool.items():
        if c['stage'] and len(c['claimed'])>1:
            if 'signature' not in c:c['signature']=signatures.check([facts[j]['text'] for j in c['claimed']],c['text'])
            if c['signature']['details']['status']=='conflict':continue
        edges[i]=c['claimed']
    log['signature_seconds']=log.get('signature_seconds',0)+time.perf_counter()-t
    return edges

STOP=set('the to in of for and his her she he a on was is with as has from that this are had it at by s an i be about their their they will'.split())
def groups(facts,prices,method):
    # Local topic similarity via IDF weighted token cosine, excluding timestamp headers
    words={k:set(re.findall('[a-z]+',re.sub(r'^\d+ \w+[,]? \d{4} ','',v['text']).lower()))-STOP for k,v in facts.items()}
    freq={}
    for toks in words.values():
        for w in toks:freq[w]=freq.get(w,0)+1
    w2={w:(math.log((1+len(words))/(1+n))+0.25)**2 for w,n in freq.items()}
    def weight(x):return sum(w2[t] for t in sorted(x))
    norm={k:math.sqrt(weight(v)) or 1 for k,v in words.items()}
    seen=set();ranking=[]
    for i,a in words.items():
        if i[0]!='n':continue
        ns=sorted(((weight(a&b)/norm[i]/norm[j],j) for j,b in words.items() if j!=i),reverse=True)[:5]
        group=[i]+[j for s,j in ns if s>.085][:3]
        if len(group)==1 or tuple(sorted(group)) in seen:continue
        seen.add(tuple(sorted(group)))
        sim=sum(s for s,j in ns if j in group)
        score=sim if not prices or method=='S2' else prices[i] if method=='D2' else sum(prices[k] for k in group)
        ranking.append(dict(group=group,score=score,similarity=sim))
    ranking.sort(key=lambda r:(-r['score'],-r['similarity'],r['group']))
    selected=[];used=set()
    for r in ranking:
        if used.isdisjoint(r['group']):
            selected.append(r['group']);used.update(r['group'])
            if len(selected)==2:break
    return selected,ranking
def triple(facts,c):
    claimed=c['claimed']
    return [list(dict.fromkeys(facts[j]['evidence'] for j in claimed)),[facts[j]['text'] for j in claimed],c['text']]
def audit_batches(batch,call,log,kind='audit'):
    results={}
    for chunk in batch:
        if not chunk:continue
        prompt=P.AUDIT+'\n'+json.dumps(list(chunk.values()),ensure_ascii=False,separators=(',',':'))
        out=call(prompt,384,kind)
        rows=read(out,log['errors'])
        if not isinstance(rows,list) or len(rows)!=len(chunk):
            log['errors'].append('audit_length_or_format');rows=[None]*len(chunk)
        for (i,(_,targets,_)),v in zip(chunk.items(),rows):
            n=len(targets)
            if not isinstance(v,str) or not re.fullmatch(f'[YNU]/[YNU]{{{n}}}/[YNU]{{{n}}}',v):
                log['errors'].append('unknown_audit:'+i);results[i]=None
            else:results[i]=v.split('/')
    return results
def admitted(pool,judgments):
    edges={i:c['claimed'] for i,c in pool.items() if not c['stage']}
    for i,x in judgments.items():
        if x and x[0]=='Y':
            edges[i]=[j for j,s,r in zip(pool[i]['claimed'],x[1],x[2]) if s==r=='Y']
    return edges

def optimize_update(arm,cap,prev,session,call,log,replay=None):
    errors=log['errors']; greedy=arm=='JG'
    if replay:
        obj=replay
    else:obj=read(call(P.JOINT+allowed(prev,session),1450,'joint'),errors)
    start=time.perf_counter()
    init=make_pool(prev,session,obj,log)
    log['reconstruction_pool_seconds']=time.perf_counter()-start
    if not init:return fallback(prev,session,cap,log)
    facts,pool,add=init
    log.update(facts=facts,pool=pool)
    initial=screen(facts,pool,log)
    if arm in ['S2','D2','C2','JS']:
        log['initial']=solve(facts,pool,initial,prices=True)
    if arm in ['S2','D2','C2']:
        start=time.perf_counter()
        p=log['initial']['prices']
        if not p:errors.append('prices_unavailable')
        targets,ranking=groups(facts,p,arm)
        log.update(groups=targets,ranking=ranking,group_seconds=time.perf_counter()-start)
        if targets:
            data=[[facts[i]['text'] for i in g] for g in targets]
            obj2=read(call(P.SECOND+'\n'+json.dumps(data,ensure_ascii=False),420,'additional'),errors)
            if type(obj2)==list and len(obj2)==len(targets) and all(valid(v) for v in obj2):
                for i,(s,g) in enumerate(zip(obj2,targets)):
                    add('t'+str(i),s.strip(),g,2)
            else:errors.append('stage2_format')
        else:log['skip_reason']='no related pair'
    provisional=screen(facts,pool,log)
    likely=solve(facts,pool,provisional,cap,greedy)
    log['provisional']=likely
    audit_ids=[i for i in likely['selected'] if pool[i]['stage']]
    backups=[i for i in likely['omitted'] if i[0]=='n']
    # Up to four extra atom backups for selected merges or omitted targets
    backups.extend(j for i in audit_ids for j in pool[i]['claimed'] if j[0]=='n' and j not in audit_ids)
    shortlist=list(dict.fromkeys(audit_ids+list(dict.fromkeys(backups))[:4]))
    log['audit_ids']=shortlist[:24]
    if len(shortlist)>24:errors.append('audit_budget')
    batches=[{i:triple(facts,pool[i]) for i in shortlist[k:k+12]} for k in (0,12)]
    judgments=audit_batches(batches,call,log)
    log['judgments']=judgments
    log['target_errors']=[j for i,x in judgments.items() if x for j,s in zip(pool[i]['claimed'],x[1]) if s!='Y']
    final_edges=admitted(pool,judgments)
    final=solve(facts,pool,final_edges,cap,greedy)
    log['final']=final
    if final['omitted'] and cap is None:
        errors.append('no_audited_full_cover')
        # retain accepted versions, then append the source turns of uncovered targets without credit
        partial=solve(facts,pool,final_edges,sum(c['cost'] for c in pool.values())+100,greedy)
        log['continuation']=partial
        missed={facts[j]['turn'] for j in partial['omitted'] if j[0]=='n'}
        return fallback(pack(pool,partial['selected']),session,None,log,missed)
    if cap and final['omitted']:log['lossy']=True
    if not final['selected']:
        errors.append('no_solution');return fallback(prev,session,cap,log)
    return pack(pool,final['selected'])

def update(arm,track,prev,session,backend,replay=None):
    start=time.perf_counter()
    cap={'B':1000,'F':None,'B15':1500}[track]
    log=dict(arm=arm,track=track,session=session['session'],previous_hash=sha(prev),calls=[],errors=[])
    assert prev=='' or prev.endswith('\n')
    assert cap is None or count(prev)<=cap
    allowed(prev,session)
    def call(prompt,limit,kind):
        assert sum((c['kind']=='audit')==(kind=='audit') for c in log['calls'])<2
        r=backend(prompt,limit,kind)
        log['calls'].append(dict(r,prompt=prompt));return r
    mem=direct(arm,cap,prev,session,call,log) if arm in ['B1','B2','B1s','B1p'] else optimize_update(arm,cap,prev,session,call,log,replay)
    log.update(memory=mem,tokens=count(mem),bytes=len(mem.encode()),text_tokens=sum(count(s) for s in mem.splitlines()),records=len(mem.splitlines()),memory_hash=sha(mem))
    assert not cap or log['tokens']<=cap
    log['seconds']=time.perf_counter()-start
    return log
