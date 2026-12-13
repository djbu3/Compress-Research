from summarize import *
text=['# Three-session pilot on conv-41','The same fixed current dialogue is supplied to each method. B caps the complete persisted memory at 1,000 Qwen tokens. F is preservation-first. Input and output usage counts verifier requests too. See the linked JSON for complete immutable prompts, alternatives, LP prices, provisional and admitted edge lists, source spans and solver outcomes.']
for sess in load('inputs/conv-41.json')[:3]:
    i=sess['session']
    text+=['',f'## Session {i} • '+sess['date'],'']
    for t in sess['turns'][:4]:text+=['> '+t['dia_id']+' '+t['speaker']+' — '+t['text'],'']
    text+=['|Trajectory|Stored tokens|Bytes|Gen calls|Audit calls|Input|Output|Seconds|Uncovered rows|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    files=sorted(Path('pilot').glob(f'conv-41/*/{i:03d}.json'))
    for p in files:
        d=load(p);cs=d['calls'];v=sum(r['kind']=='audit' for r in cs)
        text+=['|'+'|'.join(map(str,[f'[{p.parent.name}]({p})',d['tokens'],d['bytes'],len(cs)-v,v,sum(r['in_tokens'] for r in cs),sum(r['out_tokens'] for r in cs),round(d['seconds'],2),len(d['final']['omitted']) if 'final' in d else 'NA']))+'|']
    seen=set()
    for p in files:
        d=load(p);text+=['','### '+p.parent.name,'']
        if d['errors']:text+=['Errors recorded in trace '+', '.join(d['errors']),'']
        if 'initial' in d:
            text+=['Provisional duals in row order','','```',str(d['initial']['prices']),'```','','|Candidate|Text|Cost|Claims|Estimate|Audited|Selected|','|---|---|---:|---|---|---|---|']
            for j,c in d['pool'].items():
                if c['stage']==0:continue
                text+=['|'+'|'.join(map(str,[j,c['text'].replace('|','/'),c['cost'],','.join(c['claimed']),','.join(d['provisional']['edges'].get(j,[])) or '—',','.join(d['final']['edges'].get(j,[])) or ('none' if j in d['audit_ids'] else 'unchecked'),'yes' if j in d.get('continuation',d['final'])['selected'] else '']))+'|']
        if d['memory_hash'] not in seen:text+=['','Stored memory','','```text',d['memory'].rstrip(),'```']
        else:text+=['','Identical stored bytes to an earlier trajectory above.']
        seen.add(d['memory_hash'])
Path('PILOT.md').write_text('\n'.join(text)+'\n')
