"""Independent retrospective audit of the uncapped archive. No policy or model writes."""
import csv, gzip, hashlib, json, os, sys, re
from pathlib import Path
from collections import defaultdict, Counter
from statistics import mean

ROOT = Path(__file__).resolve().parent
STUDY = Path(os.environ.get('LIFELONG_MATH',Path.home()/'lifelong_math')).resolve()
D = STUDY/'inputs'
os.environ['BASE']=str(D/'frozen')
sys.path.insert(0,str(D/'src'))
import memory
import numpy as np

HIST=('42','43','44','47','48','49','50')
STREAMS=('event','atom','raw')
FINAL=999
def read(p):return json.loads(p.read_text())
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def load(p):
    with p.open() as f:return list(csv.DictReader(f))
def export(name,items):
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n')
        w.writeheader();w.writerows(items)
def group(rows):
    result=defaultdict(list)
    for r in rows:result[r['h']].append(r)
    return result
def fraction(rows,key):
    return 100*mean(mean(float(r[key]) for r in g) for g in group(rows).values())
def headline(rows,keys):
    return dict(n=len(rows),histories=len(group(rows)),**{k:fraction(rows,k) for k in keys})
def replay(h,a):
    """Rebuild first visibility of every signed witness group from append-only text."""
    state=read(D/f'snap/{h}/{a}_all.json'); x=state['records']
    chain=read(D/f'chron/{h}/{a}_all.json')
    prev='';appears=defaultdict(list);j=0
    for k,s in enumerate(chain,1):
        assert s['step']==k and digest(prev)==s['prior'] and digest(s['state'])==s['sha']
        assert s['state'].startswith(prev)
        text=memory.passages(memory.unpack(s['state']))
        assert text==x[:len(text)]
        while j<len(text):
            appears[x[j]].append((j,k));j+=1
        prev=s['state']
    assert prev==state['memory'] and j==len(x)
    if a=='raw':
        raw=read(D/f'snap/{h}/raw.json')
        assert raw['records']==x and digest(raw['memory'])==raw['sha']
        with gzip.open(D/f'frozen/scores/review/conv-{h}.jsonl.gz','rt') as f:
            out=next(v for v in map(json.loads,f) if v['key']==raw['source_key'])
        assert out['digest']==raw['sha'];e=out['evidence']
    else:e=read(D/f'review/{h}/{a}_all.json')
    def first(groups):
        """A witness may match any exact duplicate. Greedy subsequence match minimizes final position."""
        end=FINAL+1
        for g in groups:
            assert len(g)>0 and min(g)>=1 and max(g)<=len(x)
            last=-1
            for idx in sorted(g):
                last,k=next((p,t) for p,t in appears[x[idx-1]] if p>last)
            end=min(end,k)
        return end
    return {int(i):tuple(first(w) for w in signs) for i,signs in e.items()},len(chain)
def grade(paths,marks,k=FINAL):
    best=0;contradiction=False;least=FINAL
    for path in paths:
        if path['first']>k:continue
        counter=0;bad=False
        for i in path['atoms']:
            pos,neg=marks[i]
            if neg<=k:bad=True
            elif pos<=k:counter+=1
        best=max(best,counter/len(path['atoms']))
        if not bad:least=min(least,len(path['atoms'])-counter)
        contradiction |= bad
    return ('E' if best==1 else 'C' if contradiction else 'M'),best,least
def union(ev,other):
    return {i:(min(ev[i][0],other[i][0]),min(ev[i][1],other[i][1])) for i in ev}
def flags(scores):
    e,a,r=[int(scores[t]=='E') for t in STREAMS]
    return dict(event=e,atom=a,raw=r,both=e*a,only_atom=(1-e)*a,only_event=e*(1-a),neither=(1-e)*(1-a),
                recovered_raw=(1-e)*r,event_C=int(scores['event']=='C'),atom_C=int(scores['atom']=='C'),raw_C=int(scores['raw']=='C'))
def key_grade(firsts):return 'C' if firsts[1]<=FINAL else 'E' if firsts[0]<=FINAL else 'M'
def study():
    timeline={(r['h'],int(r['q']),r['arm']):r['trace'] for r in load(STUDY/'tables/lifetime.csv') if r['policy']=='all' and r['cap']=='0'}
    with gzip.open(STUDY/'screens/support_private.gz','rt') as f:
        prior={(r['h'],r['id'],r['arm'].removesuffix('_all')):r for r in map(json.loads,f)}
    questions=[];facts=[];states=[]
    for h in HIST:
        ref=read(D/f'frozen/audit/sets/conv-{h}.json')
        W={};by_id={};qcnt=0
        for a in STREAMS:
            W[a],nsteps=replay(h,a)
            assert nsteps==len(read(D/f'sources/conv-{h}.json'))
        for row in ref['panel']:
            if row['kind']!='positive':continue
            qcnt+=1
            q,begin,paths=row['qid'],row['first'],row['paths']
            assert begin==min(v['first'] for v in paths)
            ids=sorted({i for p in paths for i in p['atoms']})
            lens=[len(p['atoms']) for p in paths]
            marks={a:{i:W[a].get(i,(FINAL+1,FINAL+1)) for i in ids} for a in STREAMS}
            scores={};firsts={};fractions={};need={}
            for a in STREAMS:
                trace=''.join(grade(paths,marks[a],k)[0] for k in range(begin,nsteps+1))
                assert trace==timeline[h,q,a],(h,q,a,trace,timeline[h,q,a])
                final,part,min_cost=grade(paths,marks[a]);assert final==trace[-1]
                scores[a]=final;fractions[a]=part;need[a]=min_cost;firsts[a]=trace[0]
                states.append(dict(h=h,q=q,arm=a,first_step=begin,trace=trace,initial=int(trace[0]=='E'),ever=int('E' in trace),never=int('E' not in trace),
                    late=int(trace[0]!='E' and trace[-1]=='E'),lost=int('E' in trace and trace[-1]!='E'),complete=int(final=='E'),
                    empty=int(final=='M' and part==0),partial=int(final=='M' and part>0),conflict=int(final=='C'),fraction=part,
                    one_missing_on_clean_route=int(min_cost==1)))
            for i in ids:
                if i in by_id:continue
                s={t:key_grade(marks[t][i]) for t in STREAMS}
                for t in STREAMS:
                    chk=prior[h,i,t]
                    assert int(s[t]=='E')==chk['support'] and int(s[t]=='C')==chk['conflict']
                T=set(prior[h,i,'event']['slot']);tx=ref['atoms'][i]
                if re.search(r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December|(?:19|20)\d\d)\b',tx):T.add('calendar')
                if re.search(r'\b(?:hop(?:e|es|ed|ing)|plan(?:s|ned|ning)?|want(?:s|ed|ing)?|intend(?:s|ed|ing)?|wish(?:es|ed)?|dream(?:s|ed|ing)?|consider(?:s|ed|ing)?)\b',tx,re.I):T.add('intention')
                by_id[i]=dict(h=h,i=i,tags=' '.join(sorted(T)),state=''.join(s[t] for t in STREAMS),**flags(s),
                    event_plus_atom=int(key_grade(union(marks['event'],marks['atom'])[i])=='E'),
                    opposites=int(set([s['event'],s['atom']])=={'C','E'}))
            e,a,r=[scores[t]=='E' for t in STREAMS];joined=grade(paths,union(marks['event'],marks['atom']))[0]
            joined_raw=grade(paths,union(marks['event'],marks['raw']))[0]
            # Highest support if one could choose atomic witnesses selectively and ignore
            # all new contradictions. Existing negative evidence cannot be removed.
            optimistic={i:(min(marks['event'][i][0],marks['atom'][i][0]),marks['event'][i][1]) for i in ids}
            upper=grade(paths,optimistic)[0]
            assert (joined!='E' or upper=='E') and (not e or upper=='E')
            questions.append(dict(h=h,q=q,first=begin,category=row['benchmark']['category'],min_width=min(lens),max_width=max(lens),routes=len(paths),
                tags=' '.join(sorted(set().union(*(by_id[i]['tags'].split() for i in ids)))),state=''.join(scores[t] for t in STREAMS),
                event_fraction=fractions['event'],atom_fraction=fractions['atom'],raw_fraction=fractions['raw'],**flags(scores),
                event_plus_atom=int(joined=='E'),event_plus_raw=int(joined_raw=='E'),upper=int(upper=='E'),alternative=int(e or a),
                cross_gain=int(not e and not a and joined=='E'),cross_harm=int((e or a) and joined!='E'),cross_loss_event=int(e and joined!='E'),
                opposite=int({scores['event'],scores['atom']}=={'C','E'}),missing_for_clean_event=need['event'] if need['event']<FINAL else '',
                one_away=int(need['event']==1),one_and_possible=int(need['event']==1 and upper=='E'),
                partial=int(scores['event']=='M' and fractions['event']>0),empty=int(scores['event']=='M' and fractions['event']==0),
                never_event=int('E' not in timeline[h,q,'event']),atom_first_only=int(firsts['atom']=='E' and firsts['event']!='E')))
        facts.extend(by_id.values())
    assert len(questions)==1001 and len(facts)==1645 and len(states)==3003
    export('questions',questions);export('facts',facts);export('states',states)
    streams=[]
    for a in STREAMS:
        g=[s for s in states if s['arm']==a]
        assert all(s['lost']==0 or s['conflict']==1 for s in g)
        shape=headline(g,['initial','ever','never','late','lost','complete','partial','empty','conflict','fraction'])
        streams.append(dict(arm=a,**shape))
    export('summary',streams)
    allrows=[];history=[];cross=[];diff=[]
    axes=['all','time','calendar','role','modality','intention','negation','quantity']
    for level,items in [('question',questions),('premise',facts)]:
        subset={t:[i for i in items if t=='all' or t in i['tags'].split()] for t in axes}
        if level=='question':
            subset.update({key:[v for v in items if test(v)] for key,test in {
                'one':lambda v:v['min_width']==1,'two':lambda v:v['min_width']==2,'three_plus':lambda v:v['min_width']>=3,
                'multi':lambda v:v['min_width']>=2, 'one_route':lambda v:v['routes']==1,'alternatives':lambda v:v['routes']>1,
                'event_miss':lambda v:not v['event'],'event_never':lambda v:v['never_event'],
                'event_incomplete':lambda v:v['partial'],'event_zero':lambda v:v['empty']}.items()})
        cols=list(flags(dict(zip(STREAMS,'EEE'))))+['event_plus_atom']
        if level=='question':
            cols+=['event_fraction','atom_fraction','raw_fraction','event_plus_raw','alternative','upper','cross_gain','cross_harm','cross_loss_event','opposite','one_away','one_and_possible','partial','empty','never_event','atom_first_only']
        else:cols+=['opposites']
        for key,rows in subset.items():
            z=dict(level=level,tag=key,**headline(rows,cols));allrows.append(z)
            for h,g in group(rows).items():
                history.append(dict(level=level,tag=key,h=h,n=len(g),**{k:sum(r[k] for r in g) for k in cols}))
        for st,n in sorted(Counter(r['state'] for r in items).items()):
            cross.append(dict(level=level,event=st[0],atom=st[1],raw=st[2],n=n,macro=100*mean(mean(r['state']==st for r in g) for g in group(items).values())))
        for k in ['atom','raw','event_plus_atom']+(['event_plus_raw','alternative','upper'] if level=='question' else []):
            x=np.asarray([100*mean(r[k]-r['event'] for r in g) for g in group(items).values()])
            b=np.random.default_rng(971).choice(x,(20000,len(x)),replace=True).mean(axis=1)
            diff.append(dict(level=level,comparison=k,delta=x.mean(),lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),wins=int((x>0).sum())))
    for f,arr in [('strata',allrows),('counts',history)]:
        keys=list(dict.fromkeys(k for v in arr for k in v))
        export(f,[{k:v.get(k,'') for k in keys} for v in arr])
    export('overlap',cross);export('paired',diff)
    print('Lifetime and signed premise checks passed for',len(states),'question histories and',len(facts),'distinct premise IDs')
if __name__=='__main__':study()
