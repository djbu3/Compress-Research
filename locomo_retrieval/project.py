"""Freeze the available text. No model inference and no access to past QA predictions."""
from pathlib import Path
import sys,hashlib,shutil,json,re,collections,time
ROOT=Path(sys.argv[1] if len(sys.argv)>1 else '../locomo_compaction')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
    data=(ROOT/p).read_bytes()
    assert sha(data)==hashes[str(p)],p
    return json.loads(data)
def emit(p,val):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(val,ensure_ascii=False,separators=(',',':')))
hashes={s[66:]:s[:64] for s in (ROOT/'artifact_hashes.txt').read_text().splitlines()}
for fn in ['split_manifest.json','data_manifest.json','tokenizer.json','offline/upstream/LICENSE.txt','artifact_hashes.txt','model_manifest.json','frozen_evaluation_manifest.json']:
    p=Path('assets')/Path(fn).name;p.parent.mkdir(exist_ok=True)
    if fn!='artifact_hashes.txt':assert sha((ROOT/fn).read_bytes())==hashes[fn]
    shutil.copyfile(ROOT/fn,p)
for path in sorted((ROOT/'inputs').glob('conv-*.json')):
    c=path.stem
    sessions=read(path.relative_to(ROOT))
    questions=read(Path('offline',path.name))
    emit('queries/'+path.name,[q['question'] for q in questions])
    emit('audit/source/'+path.name,sessions)
    emit('audit/benchmark/'+path.name,questions)
    entries=[];log=[];costs={}
    def record(run,arm,k,text,src,gen=[],ver=[],misc=0,elapsed=None,errors=[],prev=None):
        key=f'{run}/{arm}/{k:03}'
        digest=sha(text.encode())
        entries.append(dict(key=key,session=k,run=run,arm=arm,memory=text,digest=digest))
        usage=dict(key=key,src=str(src),digest=digest,previous=prev,gen=len(gen),ver=len(ver),
        gen_in=sum(x['in_tokens'] for x in gen),gen_out=sum(x['out_tokens'] for x in gen),
        ver_in=sum(x['in_tokens'] for x in ver),ver_out=sum(x['out_tokens'] for x in ver),
        generation_s=sum(x['seconds'] for x in gen),verification_s=sum(x['seconds'] for x in ver),
        signature_s=misc,update_s=elapsed,errors=errors,shared=sum(bool(x.get('shared')) for x in gen+ver))
        log.append(usage);costs[key]=usage
    text=''
    def rawline(t):return t['speaker']+'| '+re.sub(r'\s+',' ',t['text']).strip()
    for s in sessions:
        last=sha(text.encode())
        text+=''.join(s['date'].split(' on ')[-1]+' '+rawline(t)+'\n' for t in s['turns'])
        record('raw','raw',s['session'],text,'inputs/'+path.name,prev=last)
    for run,sub in [('eval','eval'),('dev','dev'),('dev','short'),('dev','prose'),('pilot','pilot'),('failed','pilot_format_failure/pilot'),('paired','paired')]:
        for p in sorted((ROOT/sub/c).glob('*_*/*.json')):
            rel=p.relative_to(ROOT);x=read(rel)
            assert x['conv']==c and x['memory_hash']==sha(x['memory'].encode())
            arm=p.parent.name;k=x['session']
            if run!='paired':assert x['previous_hash']==(costs[f'{run}/{arm}/{k-1:03}']['digest'] if k>1 else sha(b''))
            gen=[i for i in x['calls'] if i['kind']!='audit']
            if run=='paired':
                z=read(Path('pilot' if c=='conv-41' else 'dev',c,'JS_B',p.name))
                assert z['previous_hash']==x['previous_hash']
                gen+=[i for i in z['calls'] if i['kind']=='joint']
            record(run,arm,k,x['memory'],rel,gen,[i for i in x['calls'] if i['kind']=='audit'],x.get('signature_seconds',0),x['seconds'],x.get('errors',[]),x['previous_hash'])
    for p in sorted((ROOT/'verifier'/c).glob('*.json')):
        y=read(p.relative_to(ROOT));orig=read(y['src'])
        for v in ['V0','V1','V2','V3']:
            data=y[v];pool=orig['pool']
            text=''.join(pool[i]['text']+'\n' for i in data['selected'])
            record('policy',v,orig['session'],text,p.relative_to(ROOT),[i for i in orig['calls'] if i['kind']=='joint'],
                   [i for i in y['calls'] if i['kind']=='V0'] if v=='V0' else [i for i in orig['calls'] if i['kind']=='audit'] if v=='V3' else [],
                   y.get('signature_seconds',0) if v in ('V1','V2') else orig.get('signature_seconds',0) if v=='V3' else 0,
                   prev=orig['previous_hash'])
    assert len(entries)==len(costs)
    emit('states/'+path.name,entries);emit('charges/'+path.name,log)
    print(c,len(questions),collections.Counter(r['run'] for r in entries),len({r['digest'] for r in entries}))
