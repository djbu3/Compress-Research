"""Make publication-checkable descriptive tables from the terminal logs."""
from collections import defaultdict,Counter
from pathlib import Path
import csv,json,math,sys,itertools
from statistics import mean
from summarize import write
import numpy as np
def rows(f):return list(csv.DictReader(open(f)))
def arm(r):return r['track']+' '+r['arm']
def q(x):return f'{float(x)*100:.2f}' if x not in ('',None) else 'NA'
def z(x):return f'{round(float(x)):,}'
def ratio(x,y):return f'{x}/{y}' if int(y)>0 else 'NA'
def table(head,lines):
    return ['','|'+'|'.join(head)+'|','|'+'|'.join(['---']*len(head))+'|']+['|'+'|'.join(map(str,row))+'|' for row in lines]+['']
def boot(pairs):
    if not pairs:return ('NA',)*3
    r=np.random.default_rng(17).choice(pairs,(2000,len(pairs))).mean(1)
    return tuple(round(x,3) for x in (np.mean(pairs),np.quantile(r,.025),np.quantile(r,.975)))
def make(dest,sets,blind,split):
    docs=['# '+('Frozen comparison' if split=='eval' else 'Complete development histories')+' in numbers','All rates are percentages. Each conversation contributes equal weight to the QA means. The retention panel has 18 equally weighted targets in every history. Cost columns charge each method for its own logical requests. Latencies are measured per update under load.']
    met={arm(r):r for s in sets for r in rows(s+'/method_summary.csv')}
    qa={(arm(r),r['metric']):r for s in sets for r in rows('qa/'+s+'/'+split+'/qa_scores.csv')}
    fs={arm(r):r for s in blind for r in rows('blind/'+s+'/summary.csv')}
    rs={arm(r):r for s in sets for r in rows(s+'/robustness.csv')}
    fc={(arm(r),r['conv']):r for s in blind for r in rows('blind/'+s+'/per_conversation.csv') if r['endpoint']=='True'}
    qc={(arm(r),r['conv']):r for s in sets for r in rows('qa/'+s+'/'+split+'/qa_per_conversation.csv')}
    mc={(arm(r),r['conv']):r for s in sets for r in rows(s+'/per_conversation_summary.csv')}
    assert set(mc)==set(fc)==set(qc)
    combined=[]
    order=sorted(met)
    for key in sorted(mc):
        c=mc[key].copy()
        for prefix,d in [('QA_',qc[key]),('audit_',fc[key])]:c.update({prefix+k:v for k,v in d.items() if k not in ['conv','track','arm']})
        combined.append(c)
    write(dest+'/all_metrics.csv',combined)
    def em(k,r):return q(qa[k,r]['macro'])
    docs+=['## Utility by question category','Categories 1 to 4 use the upstream F1 scorer. Category 5 measures abstention. Empty or truncated completions score zero. The pooled mean weights by question.']
    docs+=table(['Arm','Multi-hop','Temporal','Open','Single','1–4 macro','95% CI','1–4 pooled','5','Worst 1–4'],[
      [k,*[em(k,'cat'+str(i)) for i in range(1,5)],em(k,'qa14'),q(v['lo95'])+' to '+q(v['hi95']),q(v['micro']),em(k,'cat5'),v['worst_conv']+' '+q(v['worst'])] for k in order for v in [qa[k,'qa14']]])
    docs+=['## Endpoint retention and reverse claim audit','The last transition has three new targets in each conversation. Historical survival uses the previously supported subset. U and X in the claim sample mean uncertain and excluded. The unsupported count is pooled over supported and unsupported first assertions. An empty denominator is NA.']
    docs+=table(['Arm','Full recovery','Partial','Conflict','Absent','Unclear','New','Prior held','Unsupported','U','X'],[[k,ratio(f['E'],f['retention_n']),f['P'],f['C'],f['A'],f['U'],ratio(f['acquisition_positive'],f['acquisition_n']),ratio(f['conditional_positive'],f['conditional_n']),ratio(f['claim_N'],int(f['claim_N'])+int(f['claim_S'])),f['claim_U'],f['claim_X']] for k in order for f in [fs[k]]])
    docs+=table(['Arm','Temporal','Modality','Negation','Quantity','Attribution'],[[k]+[ratio(fs[k][m+'_positive'],fs[k][m+'_n']) for m in ['temporal','modality','negation','quantity','attribution']] for k in order])
    docs+=['These overlapping flags describe the reference target. A missed flagged target can be absent for other reasons. Inspect the label and evidence in the individual audit files before diagnosing an error.']
    docs+=['## Stored state and update failures']
    docs+=table(['Arm','Updates','End tokens','End bytes','Max tokens','Over 1k','No change','Source fallback','Lost cover¹','Malformed joint','Length stop','Audit limit'],[
      [k,v['n'],f"{float(v['last_tokens']):.1f}",z(v['last_bytes']),v['peak'],v['over1000'],r['copy_prior_only'],v['fallback'],str(int(v['lossy'])+int(r['missing_cover'])) if k.split()[1] in ('JG','JS') else 'NA',r['malformed_stage1'],r['truncated'],r['exhausted']] for k in order for v,r in [(met[k],rs[k])]])
    docs+=['¹ Lossy budgeted selection in B or missing audited full cover in F, among updates with a usable matrix. Invalid joint outputs without a matrix are recorded separately. Fallback, errors and unchanged states overlap. An overrun in F is allowed. Direct methods have no matrix certificate.']
    docs+=['## Maintenance costs']
    docs+=table(['Arm','Generation calls','Gen input','Gen output','Audit calls','Audit input','Audit output','Tokens/update','p50 s','p95 s','Unshared p95 s'],[
      [k,*[z(v[a]) for a in ('gen_calls','gen_in_tokens','gen_out_tokens','verify_calls','verify_in_tokens','verify_out_tokens','cost_per_update')],*[f"{float(v[a]):.2f}" if v[a] else 'NA' for a in ('p50','p95','unshared_p95')]] for k in order for v in [met[k]]])
    docs+=table(['Arm','Signature s','Group s','Solver s','Pool s','Gen request s','Audit request s','Reused calls','Charged request p95 s'],[[k,*[f"{float(v[a])/1000:.3f}" for a in ('signature_ms','group_ms','solver_ms','pool_ms')],z(v['gen_seconds']),z(v['verify_seconds']),v['shared_calls'],f"{float(v['request_p95_if_charged_shared']):.2f}"] for k in order for v in [met[k]]])
    docs+=['Signature, group, pool construction and solver times are local elapsed totals. Solver time includes matrix building and checking. Request seconds sum concurrent durations and cannot serve as campaign wall time. Charged p95 sums the original service durations within each update even on exact research reuse. It excludes local work and still reflects server prefix caching.']
    docs+=['## Separate answerer costs']
    docs+=table(['Arm','Questions','Truncations or errors','Input','Output','Summed request s','1–4 abstentions'],[[k,*[z(sum(float(v[m]) for (a,c),v in qc.items() if a==k)) for m in ['n','errors','in_tokens','out_tokens','summed_request_seconds','qa14_abstentions']]] for k in order])
    docs+=['## Conversation breakdown']
    docs+=table(['Arm','Conversation','1–4','5','Recovered','End tokens','p95 s','Fallback'],[[k,c,q(qc[k,c]['qa14']),q(qc[k,c]['cat5']),fc[k,c]['E'],z(v['last_tokens']),round(float(v['p95']),2),v['fallback']] for k,c in sorted(qc) for v in [mc[k,c]]])
    pairs=[];dif=[]
    for a,b in itertools.combinations(order,2):
        if a[0]!=b[0]:continue
        for metric,data,scale in [('qa14',qc,100),('cat5',qc,100),('retention',fc,100),('unsupported',fc,100),('last_tokens',mc,1),('cost_per_update',mc,1),('p95',mc,1)]:
            diff={c:scale*(float(data[a,c][metric])-float(data[b,c][metric])) for k,c in data if k==a and data[a,c][metric] and data[b,c][metric]}
            m,l,u=boot(list(diff.values()))
            pairs.append(dict(left=a,right=b,metric=metric,n=len(diff),mean=m,lo95=l,hi95=u))
            dif+=[dict(left=a,right=b,metric=metric,conversation=c,delta=v) for c,v in diff.items()]
    write(dest+'/paired_metrics.csv',pairs);write(dest+'/paired_by_conv.csv',dif)
    docs+=['## Paired differences with 95% intervals','First arm minus second. Quality rates use percentage points. Compare absolute levels in the tables above. The bootstrap draws 2,000 samples of whole conversations with replacement at seed 17. Intervals are descriptive with few histories, especially on development. A missing denominator excludes that conversation from the affected difference only.']
    docs+=table(['Left','Right','Metric','Pairs','Mean','Low','High'],[list(p.values()) for p in pairs])
    Path(dest,'TABLES.md').write_text('\n'.join(docs)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='dev':make('dev',['dev','short','prose'],['devjoint','devdirect'],'dev')
    else:make('eval',['eval'],['eval'],'eval')
