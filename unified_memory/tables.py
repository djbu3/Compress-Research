"""One row per model and deployment. Raw denominators are in metrics and cases."""
from lib import *
def md(headers,body):
    return '\n'.join(['| '+' | '.join(map(str,r))+' |' for r in [headers,['---']*len(headers),*body]])+'\n'
def integer(x):return int(round(float(x)))
def signed(z):return f"{float(z['delta'])*100:+.1f} [{float(z['lo'])*100:+.1f}, {float(z['hi'])*100:+.1f}]"
def cross():
    files=[rows('results/'+s+'_cases.csv') for s in ('small','large')]
    tab=[];case=[]
    for a,b in zip(*files,strict=True):
        assert (a['id'],a['method'],a['key'])==(b['id'],b['method'],b['key'])
        if a['kind']!='clarified':case.append(dict(a=a,b=b,method=a['method'],h=a['h']))
    for (method,),x in group(case,'method').items():
        for metric in ['value','content','exact','joint','update','decision','wrong_edit','ask']:
            pairs=[(r['h'],int(r['b'][metric]),int(r['a'][metric])) for r in x if r['b'][metric]!='']
            ids=sorted(set(i for i,b,a in pairs))
            D=np.array([[sum(b-a for i,b,a in pairs if i==j),sum(i==j for i,b,a in pairs)] for j in ids])
            y=D[np.random.default_rng(7619).integers(0,len(ids),(10000,len(ids)))].sum(1)
            lo,hi=np.percentile(y[:,0]/y[:,1],[2.5,97.5])
            tab.append(dict(method=method,metric=metric,n=len(pairs),large_wins=sum(b>a for i,b,a in pairs),small_wins=sum(a>b for i,b,a in pairs),delta=D[:,0].sum()/len(pairs),lo=lo,hi=hi))
    table('results/readers.csv',tab)
def totals():
    E=[]
    for m in ['write','large','small']:
        c=read('results/'+m+'.json.gz')
        for k in sorted(set(q.split('/')[0] for q in c)):
            a=[r for i,r in c.items() if i.startswith(k+'/')]
            E.append(dict(worker=m,stage=k,calls=len(a),inputs=sum(x['inputs'] for x in a),outputs=sum(x['outputs'] for x in a),generation_s=sum(x['batch_s']/x['batch_n'] for x in a),truncated=sum(x['finish']!='stop' for x in a),
                noncanonical_proof=sum(bool(re.search(r'\d\s*[-–:]\s*\d',x['text'].split('|')[-1])) for x in a) if m!='write' else 0))
    table('results/compute.csv',E)
    return E
def write():
    cross();E=totals()
    s=['# Complete score tables','''Values are counts. There are 92 initial requests, 76 with an identifiable target, 40 actual change requests within those 76 and 16 ambiguous requests. A target hit requires correct operation and old or requested value. Content additionally requires the new value for edits. Exact is the ordered source citation list alone. Joint requires correct content, exact citations and successful log replay for edits. Grounded further requires assessed support in memory and context. A citation cannot establish that a rewritten statement is true.

Stored counts include sufficient ambiguity evidence for the 16 unresolved cases. Delivered is over 76. On intact transcript retrieval it means all turns in one reviewed path survived. The rewritten controls use independent semantic judgments. Unified and source-backed methods retain the complete original, so stored support is by construction. For those methods this is an availability measure even when an added view contradicts the source. Mean bytes are over 58 prefixes. Mean read costs are over the 92 requests. These are different weightings.
''']
    for m in ['large','small','supplement']:
        label=dict(large='27B primary reader',small='4B comparison reader',supplement='4B exploratory voting interventions')[m]
        s.append('## '+label)
        c=rows(f'results/{m}_cost.csv');b=rows(f'results/{m}_burden.csv')
        q=rows(f'results/{m}_paired.csv');z=rows(f'results/{m}_metrics.csv')
        s.append(md('Method|Stored /92|Delivered /76|Value /76|Content /76|Exact /76|Joint /76|Grounded /76|Edit /40'.split('|'),
            [[x[k] for k in 'method stored support positive content exact joint safe changes'.split()] for x in c]))
        s.append('### Transfer and original changes')
        s.append(md('Method|Original /24|Resolved /16|Fact /10|Temporal /12|Multi /14|Author paths /76'.split('|'),
            [[x['method']]+[next(u['joint_original' if name=='positive' else 'joint'] for u in z if u['method']==x['method'] and u['subset']==name) for name in ['revision','resolved','fact','temporal','multi','positive']] for x in c]))
        s.append('All entries above require joint recovery. The last column uses original author paths instead of the adjudicated set. Citation order is chronological. An equally valid unlisted route can fail.')
        s.append('### Action risk and burden')
        s.append(md('Method|Ask /16|Unsafe edit /16|After reply /16|Ask on clear /76|Wrong action /92|Missed strict /40|Missed content /40'.split('|'),
             [[x['method'],y['asks'],y['committed'],y['after'],y['unnecessary'],x['wrong'],y['missed_valid'],y['missed_content']] for x,y in zip(c,b,strict=True)]))
        s.append('Unsafe counts all edits on ambiguous cases. Wrong action includes those edits, changes to read questions and old or new value errors. Strict failures include citation problems. After reply requires initial ASK followed by a correct replayed edit with exact evidence. The user supplied one additional distinguishing cue only in the controlled ambiguous panel.')
        s.append('### Component costs')
        s.append(md('Method|Bytes|State tokens|Write tokens|Write ms|Rerank tokens|Rank ms|Evidence tokens|Reader in|Out|Read ms'.split('|'),
            [[x['method']]+[f"{float(x[k]):.1f}" if k.endswith('_ms') else integer(x[k]) for k in 'data_bytes storage_tokens writer_tokens writer_ms rerank_tokens retrieval_ms decoded inputs outputs reader_ms'.split()] for x in c]))
        s.append('State tokens count the serialized JSON and mode, before compression. Evidence tokens use the common 4B tokenizer on rendered text. Reader tokens are actual native tokens with instructions and user request. Rank ms is local BM25 and reranker time only. See the [separate decode and delivery check](../logs/deploy.txt). Write and read milliseconds allocate batch wall time equally within each batch. They are throughput shares, not single-request latency. No costs for user wait or electricity are inferred.')
        s.append('### Observed frontiers')
        for k,title in [('storage','Bytes vs joint'),('reader','Reader tokens vs joint'),('deployment','Bytes, writer, reranker and reader tokens vs grounded joint'),('full','Same costs plus wrong changes and unnecessary questions vs joint and changes')]:
            s.append('- '+title+' includes '+', '.join(x['method'] for x in c if x['front_'+k]=='1')+'.')
        s.append('Frontiers use observed means with weak dominance on all dimensions and strict improvement on at least one. Membership is not a statistical superiority test. The exploratory table has fewer controls.')
        s.append('### Paired differences in joint recovery')
        s.append(md(['Method minus comparison','Percentage points [95% interval]'],[[t['method']+' − '+t['ref'],signed(t)] for t in q if t['metric']=='joint' and t['subset']=='positive' and t['method'] in ['unified','route','versions','atom','raw_ce','event','current','rescale','once','divide'] and t['ref'] in (['raw_ce','source_recent_ce','route'] if m=='supplement' else ['raw','event','raw_ce'])]))
        s.append('Bootstrap uses 10,000 paired draws of whole histories within each subset and retains query weights. No adjustment for multiplicity. [All paired comparisons](../results/'+m+'_paired.csv) · [Per-item traces](../results/'+m+'_cases.csv) · [Costs](../results/'+m+'_cost.csv).')
    s+=['## Identical presentations across readers',md(['Method','27B only correct','4B only correct','Difference in joint recovery, points'],[[x['method'],x['large_wins'],x['small_wins'],signed(x)] for x in rows('results/readers.csv') if x['metric']=='joint']),
        '## Actual physical inference',md(['Worker','Stage','Calls','Input tokens','Output tokens','Batch seconds','Length stops'],[[x[k] for k in 'worker stage calls inputs outputs'.split()]+[round(x['generation_s'],2),x['truncated']] for x in E]),
        'Repeated equal prompts are executed once for each reader. Logical per-method comparisons price them independently. The extra voting and post-update calls are separate exploratory screens. [Compute trace](../results/compute.csv).']
    Path('analysis/TABLES.md').write_text('\n\n'.join(s)+'\n')
if __name__=='__main__':write()
