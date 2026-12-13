"""Offline-only packet builder and scoring for blind, span-linked LoCoMo judgments.

No QA or constructor imports. See BLIND.md for the adjudication protocol.
"""
from pathlib import Path
from collections import defaultdict
import argparse, csv, json, hashlib, re, sys

def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def read(p):
    return json.loads(Path(p).read_text())

def save(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('x') as f: json.dump(obj,f,ensure_ascii=False,indent=1)

def sorted_hash(items,key):
    return sorted(items,key=lambda x:sha('17|'+key+'|'+str(x)))

def short_claims(conv,memory,sessions,first):
    """1 per occupied first-appearance third, then fill to 4 by least sampled thirds."""
    bins=[[],[],[]]
    cuts=[len(sessions)//3,2*len(sessions)//3]
    seen=set()
    for i,line in enumerate(memory.splitlines(),1):
        if line in seen or not line.strip():continue
        seen.add(line)
        j=first[line]
        h=sum(j>cut for cut in cuts)
        bins[h].append(i)
    key=conv+'|'+sha(memory)
    ranks=[sorted_hash(b,key+'|records') for b in bins]
    sample=[]
    for r in range(4):
        for h in sorted_hash(range(3),key+'|'+str(r)):
            if r<len(ranks[h]) and len(sample)<4:
                sample.append((ranks[h][r],h))
    return sample

def prepare(conv,cohort,folders,end):
    sessions=read(Path('inputs',conv+'.json'))[:end]
    horizons=list(range(1,len(sessions)+1)) if cohort=='pilot' else [len(sessions)-1,len(sessions)]
    targets=read(Path('ledger',conv+('-pilot' if cohort=='pilot' else '')+'.json'))
    assert all(t['session']<=len(sessions) for t in targets)
    assert len(targets)==len(set(t['id'] for t in targets))
    assert targets==sorted(targets,key=lambda t:t['session'])
    # Key by actual bytes, including trailing line breaks. Only shared within this conversation.
    uses=defaultdict(list)
    for path in folders:
        prev=''
        first={}
        for s in sessions:
            j=s['session']
            row=read(path/f'{j:03}.json')
            memory=row['memory']
            if row.get('conv',conv)!=conv or row.get('session',j)!=j or row.get('previous_hash',sha(prev))!=sha(prev) or row.get('memory_hash',sha(memory))!=sha(memory):
                raise ValueError(f'Inconsistent chain {path} session {j}')
            prev=memory
            for line in memory.splitlines():first.setdefault(line,j)
            if j in horizons:
                a,tr=path.name.rsplit('_',1)
                if (row.get('arm',a),row.get('track',tr))!=(a,tr):raise ValueError(path)
                uses[memory].append((a,tr,j,first.copy()))
    states={};claims={};links=[];locations=defaultdict(list)
    for i,mem in enumerate(sorted_hash(uses,conv+'|states'),1):
        sid=f's{i:02}';max_h=max(j for a,tr,j,d in uses[mem])
        states[sid]=dict(through=max_h,n=sum(t['session']<=max_h for t in targets),memory=mem)
        for a,tr,j,d in uses[mem]:
            links.append(dict(arm=a,track=tr,session=j,state=sid,endpoint=j==len(sessions),memory_sha256=sha(mem)))
        appearances=[d for a,tr,j,d in uses[mem] if j==len(sessions)]
        if appearances:
            # For duplicate endpoint states, earliest exact match across their trajectories.
            first={line:min(x[line] for x in appearances) for line in mem.splitlines()}
            for n,h in short_claims(conv,mem,sessions,first):
                line=mem.splitlines()[n-1]
                locations[line].append(dict(state=sid,line=n,first=first[line],third=h+1))
    sampled=[]
    for i,line in enumerate(sorted_hash(locations,conv+'|claims'),1):
        q=f'q{i:02}'
        claims[q]=line
        sampled.extend(dict(sample=q,**loc) for loc in locations[line])
    private=dict(states=links,claims=sampled,ledger_sha256=sha(json.dumps(targets,sort_keys=True)),
                 sources_sha256=sha(json.dumps(sessions,sort_keys=True)))
    public=dict(states=states,claims=claims,
                targets=[{k:t[k] for k in ('id','text','session','flags')} for t in targets])
    labels=dict(states={sid:'' for sid in states},spans={sid:[] for sid in states},claims={q:[] for q in claims})
    return public,private,labels

def make(args):
    folder=Path(args.folder)
    out=Path(args.out or ('blind/'+folder.name))
    if out.exists():raise FileExistsError(f'Choose a new output path: {out}')
    convs=args.convs.split(',') if args.convs else (['conv-41'] if args.cohort=='pilot' else read('split_manifest.json')[args.cohort])
    packets={}
    if args.cohort=='pilot' and convs!=['conv-41']:raise ValueError('Pilot requires conv-41')
    for c in convs:
        if args.arms:
            dirs=[folder/c/(a+'_'+tr) for a in args.arms.split(',') for tr in args.tracks.split(',')]
        else:
            dirs=sorted(p for p in (folder/c).glob('*_*') if p.is_dir() and p.name.rsplit('_',1)[1] in args.tracks.split(','))
        if not dirs or len(set(dirs))!=len(dirs):raise ValueError(f'Missing or duplicate arm for {c}')
        packets[c]=prepare(c,args.cohort,dirs,3 if args.cohort=='pilot' else None)
    key=dict(cohort=args.cohort,folder=str(folder),argv=sys.argv,conversations={})
    for c,(public,private,labels) in packets.items():
        for field,data in public.items():save(out/'public'/c/(field+'.json'),data)
        save(out/'labels'/(c+'.json'),labels)
        private['public_sha256']=sha(json.dumps(public,sort_keys=True))
        key['conversations'][c]=private
        print(c,len(public['states']),'unique states,',len(public['claims']),'unique endpoint records')
    save(out/'private'/'key.json',key)

def show(args):
    p=Path(args.out)/'public'/args.conv
    if args.what=='targets':
        for i,t in enumerate(read(p/'targets.json'),1):print(i,t['text'])
    elif args.what=='claims':
        for i,t in read(p/'claims.json').items():print(i,t)
    else:
        states=read(p/'states.json')
        selected=list(states) if args.what=='all' else args.what.split(',')
        for sid in selected:
            row=states[sid]
            print(sid,'first',row['n'],'targets')
            for i,t in enumerate(row['memory'].splitlines(),1):print(i,t)

def decoded(states,labels):
    if set(states)!=set(labels['states']):raise ValueError('Wrong state IDs')
    decoded={}
    for sid,state in states.items():
        code=''.join(labels['states'][sid].split())
        if len(code)!=state['n'] or set(code)-set('EPCAU'):
            raise ValueError(f"{sid} needs {state['n']} labels from EPCAU, found {len(code)}")
        lines=state['memory'].splitlines()
        spans=labels['spans'][sid]
        if len(spans)!=code.count('E'):
            raise ValueError(f"{sid} needs one line pointer per E, found {len(spans)} for {code.count('E')}")
        it=iter(spans)
        out=[]
        for v in code:
            refs=str(next(it)) if v=='E' else ''
            nums=[int(i) for i in refs.split('+')] if refs else []
            if v=='E' and (not nums or min(nums)<1 or max(nums)>len(lines)):raise ValueError(f'{sid} invalid span {refs}')
            out.append((v,refs,'\n'.join(lines[n-1] for n in nums)))
        decoded[sid]=out
    return decoded

def expand(out,c,key):
    p=out/'public'/c
    public={k:read(p/(k+'.json')) for k in ['states','targets','claims']}
    if sha(json.dumps(public,sort_keys=True))!=key['public_sha256']:raise ValueError(f'Changed packet {c}')
    targets=public['targets']
    source=read(Path('inputs',c+'.json'))[:max(e['session'] for e in key['states'])]
    if sha(json.dumps(source,sort_keys=True))!=key['sources_sha256']:raise ValueError(f'Changed source {c}')
    turns={t['dia_id']:t for s in source for t in s['turns']}
    labels=read(out/'labels'/(c+'.json'))
    judgments=decoded(public['states'],labels)
    if set(public['claims'])!=set(labels['claims']):raise ValueError('Wrong sampled record IDs')
    facts=[];claims=[];history={}
    for link in sorted(key['states'],key=lambda x:(x['arm'],x['track'],x['session'])):
        sid=link['state'];j=link['session']
        for t,(v,refs,quote) in zip(targets,judgments[sid]):
            if t['session']>j:continue
            base=link['arm'],link['track'],t['id']
            previous=history.get((base,j-1))
            history[base,j]=v
            facts.append(dict(conv=c,**link,fact_id=t['id'],source_session=t['session'],flags='|'.join(t['flags']),
                              text=t['text'],label=v,retained=int(v=='E'),new=int(t['session']==j),
                              previous_label=previous or '',prior_positive='' if previous is None else int(previous=='E'),
                              line_numbers=refs,memory_span=quote))
        if not link['endpoint']:continue
        for sample in key['claims']:
            if sample['state']!=sid:continue
            q=sample['sample']
            row=labels['claims'][q]
            if len(row)!=4:raise ValueError(f'{q} needs [label,claim,sources,reason]')
            label,claim,src,reason=row
            ids=[s.strip() for s in src.split(',') if s.strip()]
            if (label not in ('S','N','U','X') or (label=='S' and not ids)
               or (label!='X' and not claim.strip()) or not reason.strip() or set(ids)-turns.keys()):
                raise ValueError(f'{q}: invalid claim judgment')
            claims.append(dict(conv=c,**link,sample=q,third=sample['third'],first=sample['first'],line=sample['line'],
                record=public['claims'][q],claim=claim,label=label,sources=src,reason=reason,
                evidence='\n'.join(d+' '+turns[d]['speaker']+' '+turns[d]['text'] for d in ids)))
    return facts,claims

def check(args):
    out=Path(args.out)
    key=read(out/'private'/'key.json')['conversations'][args.conv]
    expand(out,args.conv,key)
    print('All label counts, span references and claim formats validated.')

def sources(args):
    p=Path(args.out)/'public'/args.conv
    horizon=max(r['through'] for r in read(p/'states.json').values())
    pattern=re.compile(args.pattern,re.I)
    for session in read(Path('inputs',args.conv+'.json'))[:horizon]:
        for t in session['turns']:
            text=t['dia_id']+' '+t['speaker']+' '+t['text']
            if pattern.search(text):print(session['date'],text)

def score(args):
    out=Path(args.out);key=read(out/'private'/'key.json')
    facts=[];claims=[]
    for c,cfg in key['conversations'].items():
        try:f,r=expand(out,c,cfg)
        except Exception as exc:raise ValueError(c+' '+str(exc)) from exc
        facts.extend(f);claims.extend(r)
    for name,rows in [('fact_audit',facts),('claim_audit',claims)]:
        if not rows:continue
        with (out/(name+'.csv')).open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        print(name,len(rows),'rows')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    sub=ap.add_subparsers(required=True)
    a=sub.add_parser('make');a.add_argument('folder');a.add_argument('cohort',choices=['pilot','dev','eval'])
    a.add_argument('--arms');a.add_argument('--tracks',default='B,F');a.add_argument('--convs');a.add_argument('--out')
    a.set_defaults(func=make)
    a=sub.add_parser('show');a.add_argument('out');a.add_argument('conv');a.add_argument('what');a.set_defaults(func=show)
    a=sub.add_parser('check');a.add_argument('out');a.add_argument('conv');a.set_defaults(func=check)
    a=sub.add_parser('sources');a.add_argument('out');a.add_argument('conv');a.add_argument('pattern');a.set_defaults(func=sources)
    a=sub.add_parser('score');a.add_argument('out');a.set_defaults(func=score)
    args=ap.parse_args()
    args.func(args)
