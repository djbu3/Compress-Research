import csv,json,sys,collections,itertools
from pathlib import Path
import numpy as np
def load(path):return json.loads(Path(path).read_text())
def write(path,data):
    if not data:return
    with open(path,'w') as h:
        w=csv.DictWriter(h,list(data[0]));w.writeheader();w.writerows(data)
def flatten(folder):
    folder=Path(folder); rows=[];calls=[];errors=[]
    for path in sorted(folder.glob('conv-*/*_*/*.json')):
        l=load(path); fin=l.get('final',{}); cs=l['calls']; sel=l.get('continuation',fin).get('selected',[])
        e=fin.get('omitted',[])
        attempts=[x for k in ('initial','provisional','final','continuation') for x in l.get(k,{}).get('attempts',[])]
        info={k:l[k] for k in ['conv','arm','track','session']}
        d=dict(info,trace=str(path),tokens=l['tokens'],bytes=l['bytes'],text_tokens=l['text_tokens'],records=l['records'],
               over1000=int(l['tokens']>1000),rows=len(l.get('facts',{})),omitted=len(e),matrix_full=int(bool(fin) and not e),
               lossy=int(l.get('lossy',False)),fallback=int('source_fallback' in l),missed_acq=int(l.get('missed_acquisition',False)),
               direct_overflow=int(any('over_cap' in a['issues'] for a in l.get('proposals',[]))),errors=len(l['errors']),
               invalid_attempts=sum(bool(a['issues']) for a in l.get('proposals',[])),
               timeout=sum(a.get('code')==1 for a in attempts),unknown_judgment=sum(x is None or 'U' in ''.join(x) for x in l.get('judgments',{}).values()),
               audits=len(l.get('audit_ids',[])),selected_new=sum(i[0]!='h' for i in sel),selected_s2=sum(i.startswith('t') for i in sel),
               cross_session=sum(i.startswith('t') and any(k.startswith('h') for k in l['pool'][i]['claimed']) for i in sel),
               initial_compressed=sum(i.startswith('c') for i in l.get('pool',{})),
               signature_ms=l.get('signature_seconds',0)*1000,group_ms=l.get('group_seconds',0)*1000,pool_ms=l.get('reconstruction_pool_seconds',0)*1000,
               solver_ms=sum(l.get(k,{}).get('seconds',0) for k in ['initial','provisional','final','continuation'])*1000,
               wall_s=l['seconds'],shared_calls=sum(c['shared'] for c in cs),max_gap=max([0]+[a.get('gap') or 0 for a in attempts]))
        for typ,kinds in [('first',['joint','direct']),('second',['revision','additional']),('gen',['joint','direct','revision','additional']),('verify',['audit'])]:
            batch=[r for r in cs if r['kind'] in kinds];d[typ+'_calls']=len(batch)
            for k in ('in_tokens','out_tokens','seconds'):d[typ+'_'+k]=sum(r[k] for r in batch)
        d['cold_request_s']=sum(r['seconds'] for r in cs)
        d['maintenance']=sum(r['in_tokens']+r['out_tokens'] for r in cs)
        rows.append(d)
        for c in cs:
            calls.append(dict(info,**{k:c.get(k) for k in ('kind','shared','in_tokens','out_tokens','seconds','error','finish','prompt_sha256')}))
        if d['errors'] or d['invalid_attempts'] or d['lossy'] or d['unknown_judgment']:
            errors.append(dict(info,errors=l['errors'],proposals=l.get('proposals'),omitted=e,unknown=d['unknown_judgment'],target_errors=l.get('target_errors',[]),trace=str(path)))
    write(folder/'transitions.csv',rows);write(folder/'usage.csv',calls)
    (folder/'failures.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in errors))
    return rows
def summarize(rows,keys):
    groups=collections.defaultdict(list)
    for r in rows:groups[tuple(r[k] for k in keys)].append(r)
    result=[]
    for g,a in sorted(groups.items()):
        end={r['conv']:r for r in a}.values(); times=[r['wall_s'] for r in a]
        d=dict(zip(keys,g),n=len(a),convs=len(end),last_tokens=np.mean([r['tokens'] for r in end]),last_bytes=np.mean([r['bytes'] for r in end]),peak=max(r['tokens'] for r in a),
               mean_tokens=np.mean([r['tokens'] for r in a]),p50=np.median(times),p95=np.percentile(times,95),mean_s=np.mean(times),max_gap=max(r['max_gap'] for r in a))
        for k in ('over1000','matrix_full','omitted','lossy','fallback','missed_acq','direct_overflow','invalid_attempts','errors','unknown_judgment','timeout','audits','initial_compressed','selected_s2','cross_session','shared_calls','signature_ms','group_ms','solver_ms','pool_ms','maintenance','gen_calls','gen_in_tokens','gen_out_tokens','gen_seconds','verify_calls','verify_in_tokens','verify_out_tokens','verify_seconds','first_calls','second_calls','second_in_tokens','second_out_tokens'):
            d[k]=sum(r[k] for r in a)
        d['unique_requests']=d['gen_calls']+d['verify_calls']-d['shared_calls']
        d['cost_per_update']=d['maintenance']/len(a)
        no_share=[r['wall_s'] for r in a if not r['shared_calls']]
        d['unshared_p95']=np.percentile(no_share,95) if no_share else None
        d['request_p95_if_charged_shared']=np.percentile([r['cold_request_s'] for r in a],95)
        result.append(d)
    return result
if __name__=='__main__':
    for folder in sys.argv[1:]:
        rows=flatten(folder)
        write(Path(folder)/'per_conversation_summary.csv',summarize(rows,['conv','track','arm']))
        m=summarize(rows,['track','arm']);write(Path(folder)/'method_summary.csv',m)
        print(folder)
        for r in m:
            print(' '.join(str(round(r[k],2)) if isinstance(r[k],float) else str(r[k]) for k in ('track','arm','n','last_tokens','p50','p95','gen_calls','verify_calls','matrix_full','lossy','fallback','errors','cost_per_update')))
