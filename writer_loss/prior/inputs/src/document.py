"""Render the measured numeric appendices from CSV files without inference."""
from common import *
P=Path('tables/report')
def md(headers,rows):
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers),*rows])+'\n'
def num(t,n=2):return f'{float(t):,.{n}f}'
def render():
    out=[];push=out.append
    d={(i['arm'],i['rank']):i for i in readcsv(P/'systems.csv')}
    x={(i['arm'],i['rank'],i['kind'],i['cut']):i for i in readcsv(P/'scores.csv')}
    def grid(items):
        data=[]
        for pair in items.split():
            a,r=pair.split('/');v=d[a,r]
            data.append([a,r,num(v['tokens'],0),num(v['bytes'],0),*[num(v[c]) for c in CUTS]])
        push(md(['State','Search','Text tokens','Bytes','Full','@1','@3','@5','@10','@20','128','256','512','1,000'],data))
    push('''# Measured results

**Best practical choice for these short dialogues** — use the reversible archive and rerank the 32 most relevant overlapping pairs found by BM25. Complete support at 256 tokens rose from 32.42% to 63.08% using the same underlying turns. The full evidence ceiling stayed at 99.54%. [Deployable code](src/serve.py) reads just 26,882 bytes per history on average in the optional compressed format. The strongest selective method reached 64.08%, too small a lead to establish an advantage over the simpler method. LongMemEval favors singleton retrieval at 256.

[Interactive frontier](FRONTIER.html) · [Downloadable grid](tables/report/systems.csv) · [All counts](tables/report/scores.csv) · [Examples](CASES.md) · [Protocol and audit](EXPERIMENTS.md) · [Decision](FINDING.md)

## Reading the numbers

There are 1,001 eligible positive questions across seven previously examined histories and 202 updates. Rates below are percentages averaged equally over histories. All cuts require a complete sufficient route free of explicit conflict. Full denotes the entire text. @ columns count unique delivered passages. Numeric columns use a hard retrieved-token limit after reinstating report dates, attribution and newlines. Storage limits are separate. The complete grid has 1,120 combinations of state and retrieval configuration, including controls and some equivalent recipes. It is an exploratory grid on shared data.

Bytes count UTF-8 plus persistent search keys including scales. Group boundaries, token counts and BM25 postings are derived from memory on load. No stored offsets. Earlier archives used explicit offset metadata. See the lossless format comparison below for a separately measured physical layout. Mini is the fixed MiniLM cosine baseline. CE means cross-encoder, with the candidate count in the name. Details and adaptation limits are in [Baselines](BASELINES.md).

## Same original MiniLM search

Raw here uses factored report dates. The previous unfactored stream had 24,382 tokens. Decoded records are identical. New sessions follow the same information boundary.''')
    grid('B1p_B/mini B1_B/mini JG_B/mini B1_F/mini JG_F/mini event_all/mini atom_all/mini raw_all/mini')
    push('## Same retrieval upgrade across writers\n\nEach state gets dense retrieval of the top 96 adjacent pairs, cross-encoder scoring and deduplication. The next group uses the same lexical top 32 with no vector keys. Adjacency in generated lists describes stored order within a visible date. It does not certify an actual exchange.')
    grid('B1_F/pair96 JG_F/pair96 event_all/pair96 atom_all/pair96 raw_all/pair96 B1_F/lexpair32 JG_F/lexpair32 event_all/lexpair32 atom_all/lexpair32 raw_all/lexpair32')
    push('## What changes the ranking of the same raw turns?\n\nThe difference between 32 hybrid singletons and the proposed lift also includes extra scores. Compare against both 96-score controls. The chunk-based baseline overtakes the lexical pair recipe at 1,000. Models and methods have [different costs](tables/report/live.csv).')
    grid(' '.join('raw_all/'+r for r in 'random17 bm25 bm_pair mini_rrf mini_mf mini_pair mini_dycp late_inner e5 e5_hy e5_spread e5_joint_hy rawrag_anchor rawrag_rerank ce_lex32 ce_hy32 single96 ce_pair pair96 lexpair32 lexlift10 lexlift32 ce_max ce_lift'.split()))
    push('## Strict text budgets\n\nUse density at 1,000 and diminishing returns at 1,500, 3,000 and 6,000 for each representation. The frozen ranking is standardized MiniLM plus BM25. The lower table separates E5 and reranking. These caps apply to every serialized text state. Vector bytes remain payable. To avoid them use a lexical shortlist.')
    caps=['density1000','diverse1500','diverse3000','diverse6000']
    grid('B1p_B/mini_hy B1_B/mini_hy JG_B/mini_hy '+' '.join(f'{n}_{k}/mini_hy' for k in caps for n in ['raw','atom','event']))
    grid(' '.join(f'event_{k}/{r}' for k in caps for r in ['e5','ce_hy32','ce_lex32']))
    push('## Uncertainty\n\nPaired changes in percentage points with 20,000 history bootstrap samples, seed 17. Each pair uses exactly the same eligible questions. W/T/L counts histories. Only seven independent units for this calculation, many comparisons, no multiplicity adjustment. Intervals describe sensitivity to these histories. [All cuts, exact sign randomization and individual deltas](tables/report/paired.csv).')
    show=[];select=[('ce_lift',t) for t in ['ce_hy32','pair96','lexpair32']]+[('lexpair32',t) for t in ['mini','ce_lex32','bm_pair']]
    for t in readcsv(P/'paired.csv'):
        l,r,c=t['left'],t['right'],t['cut']
        if not ((l.startswith('raw_all/') and r.startswith('raw_all/') and (l.split('/')[1],r.split('/')[1]) in select and c=='b256') or ((l,r) in [('event_all/mini','JG_F/mini'),('atom_all/mini','JG_F/mini'),('event_all/pair96','B1_F/pair96'),('event_density1000/mini_hy','event_fifo1000/mini_hy'),('event_density1000/mini_hy','B1p_B/mini_hy')] and c in ['full','b256'])):continue
        w=int(t['wins']);z=int(t['ties']);show.append([l,r,c,num(t['delta']),num(t['lo']),num(t['hi']),f'{w}/{z}/{7-w-z}'])
    push(md(['Left','Right','Outcome','Left minus right','2.5%','97.5%','W/T/L'],show))
    push('## Acquisition and history\n\nCounts are questions aggregated over the seven histories. First means supported on the first eligible update. Never means no sufficient support at any eligible snapshot. Lost means supported at least once and absent or conflicted at the end. Final, never and lost partition the 1,001. Ever conflict can overlap. Adjacent survival averages per-history retention conditional on prior support. Old-first demonstrates how survival can look perfect despite freezing. The new trajectories project reviewed spans onto exact surviving passages. They are conditional on witness coverage. [Question timelines](tables/history_test/questions.csv) and [per-session transitions](tables/history_test/sessions.csv) include acquisition and the full [lag table](tables/history_test/summary.csv).')
    r=readcsv('tables/history_test/summary.csv')
    push(md(['State','First','Never','Lost','Final','Ever conflict','Survival %','Unchanged updates'],[[v['arm'],*[v[c] for c in 'first never lost final ever_conflict'.split()],num(v['retention']),v['unchanged']] for v in r if v['arm'].endswith('_all') or v['arm'] in ['event_'+n for n in caps+['fifo1000','old1000','random1000','detail1000','diverse1000']]]))
    push('## Mechanism at 256 tokens\n\nFor each raw question, use the simplest documented sufficient witness layout. A one-record route takes priority, followed by exactly two consecutive same-date records, other same-date evidence, evidence across report dates, or no uncontested route. This stratification uses reference information solely after ranking. Percentages here are pooled within strata. Raw can occasionally support a conflicted item by leaving a conflicting record out.')
    p=readcsv(P/'pattern.csv');push(md(['Witness layout','n','Mini','Single 32','Lift','Dense pair 96','Lexical pair 32'],[[s['group'],s['n'],*[num(s[c]) for c in 'mini ce_hy32 ce_lift pair96 lexpair32'.split()]] for s in p]))
    push('The following intervention reuses the same lexical pair scores, changes only which members are emitted, deduplicates and applies the budget. The distinct variant defers repeated dates. The conditional half-budget rule emits both members when they cost at most half the budget together, otherwise the one with higher BM25. Both corpora were already exposed. The two sets of columns use different evidence definitions.')
    me={r['rank']:r for r in readcsv('tables/mechanism_ext_test/summary.csv') if r['kind']=='positive' and r['cut']=='b256'}
    half=readcsv('tables/half/summary.csv')[1]
    push(md(['Delivery','LoCoMo all facts','LongMemEval all sessions','LongMemEval all marked messages'],[[m,num(half['complete'] if m=='half' else me[m]['rate']),num(b),num(c)] for m,b,c in [('both',35.73,17.86),('first',54.25,28.32),('second',48.8,11.11),('best',56.43,29.41),('distinct',40.31,18.74),('half',55.99,28.76)]]))
    push('LoCoMo lost 5.51 points with the half-budget rule at 128 and 0.27 at 256 versus delivering both. It was identical at 512 and 1,000. The SCAR adaptations yielded '+num(me['scar_mini']['rate'])+' and '+num(me['scar_e5']['rate'])+' at 256 with MiniLM and E5. See [all interventions](tables/mechanism_ext_test/summary.csv), [half-budget sensitivity](tables/half/summary.csv) and [transfer results](generalization/ENDPOINTS.md).')
    push('## Failure accounting\n\nMicro counts, with mean fractional evidence recall as a history macro percentage. Absent and conflict count failed retrievals with those full-state statuses. Search means all required evidence was present but the prefix failed. Partial overlaps failures. Foil is full affirmative support for a concrete adversarial premise out of 334. It is a risk indicator. The 154 excluded questions have no score. [Inspect evidence](tables/report/evidence.jsonl.gz) or [read examples](CASES.md).')
    fail=[]
    for name in 'B1p_B/mini B1_B/mini B1_F/mini JG_F/mini raw_all/mini raw_all/lexpair32 raw_all/ce_lift atom_all/pair96 event_all/pair96 event_density1000/mini_hy'.split():
        a,m=name.split('/');v=x[a,m,'positive','b256'];u=x[a,m,'negative','full'];fail.append([name,*[v[k] for k in 'complete missing conflict lost partial'.split()],num(v['fraction']),u['complete']])
    push(md(['Recipe','Complete','Absent','Conflict','Search','Partial','Fractional %','Foil'],fail))
    push('## Agreement on actual delivered sets\n\nAnother AI reader saw the required premises and delivered text, shuffled across methods, with record sets in original order. First four rows were fixed in advance, final three extended the same 70 questions. Counts are paired decisions. No reader is a human gold standard. A disagreement in either direction is plausible. [Original second reads](reread/checks.csv) and [extension](extension/checks.csv).')
    z=readcsv('reread/checks.csv')+readcsv('extension/checks.csv')
    stats=[]
    for (a,m),t in group(z,'arm rank').items():
        counts=collections.Counter((u['initial']=='E',u['second']=='E') for u in t)
        stats.append([a,m,counts[True,True],counts[True,False],counts[False,True],counts[False,False]])
    push(md(['State','Rank','Both yes','Only initial','Only second','Both no'],stats))
    push('## Deployment and maintenance\n\nThe passive UTF-8 format is used in the main tables. The following standalone containers use a four-byte payload length and DEFLATE on the text. Switch also encodes repeated speakers by exception. All reverse to exactly the original normalized text. Event and atomic streams reverse to their own generated text. Add key bytes separately if using dense retrieval.')
    g=group(readcsv('tables/codec_test.csv'),'arm')
    push(md(['State','Text tokens','UTF-8 bytes','Compressed bytes'],[[a,*[num(np.mean([f(t[k]) for t in rs]),0) for k in ['tokens','utf8','zbytes']]] for (a,),rs in g.items()]))
    push('Generation and verification totals over 202 updates. Prompt and output tokens both count. New writer seconds are allocated batch time on the Spark excluding engine startup. Earlier timings used different batching and are not a latency comparison. The event and atom costs are shared by all their admission policies inside this experiment, charged once per separate deployment. [Per-call traces](tables/report/writer.csv).')
    push(md(['Writer','Calls','Gen tokens','Checks','Check tokens','Total per update','Generation s','Verification s'],[[s['arm'],*[num(s[k],0) for k in 'gen gen_tokens verify ver_tokens'.split()],num(s['per_update']),num(s['gen_s']),num(s['verify_s'])] for s in readcsv(P/'maintenance.csv')]))
    push('Warm, one-query, model-resident latency in milliseconds from question string through returned prefix. All queries measured for the standalone raw lexical recipes, 20 questions per history for other methods. CE counts are scored examples in one batch. The live sample excludes network, model startup and index opening. [Full service measurements](tables/report/live.csv).')
    push(md(['State','Rule','N','Median','p95','CE examples','CE input tokens'],[[v['arm'],v['rank'],v['n'],*[num(v[k]) for k in ['median','p95','pairs','ce_tokens']]] for v in readcsv(P/'live.csv') if v['arm']=='raw_all' or v['rank']=='pair96' or (v['arm'].startswith('event_') and v['rank']=='ce_hy32')]))
    push('## Pareto sets\n\nThe grid retains every nondominated configuration, including equivalent ties. The two benefits are Full and complete recall at 256. Additional cost dimensions enlarge the frontier. A one-byte difference between nearly full states can preserve a point, so review the uncertainty before choosing. The raw alternative codec has its own measured deployment table above. It is separate from the matched primary grid.')
    for tag,axes in [('text','serialized tokens'),('bytes','deployed bytes'),('compute','text tokens, deployment bytes, maintenance tokens and CE evaluations'),('live','text tokens, bytes, maintenance and median latency on the measured subset'),('steady','bytes and median latency on the measured subset')]:
        p=P/('frontier_'+tag+'.csv');push(f'- [{len(readcsv(p))} configurations]({p}) for {axes}.')
    push('CE counts understate longer pair inputs and exclude embedding work. Use the latency frontier where measured. E5 dual granularity achieves strong event recall but incurs two vector arrays. A text cap alone cannot bound deployment bytes.')
    Path('RESULTS.md').write_text('\n\n'.join(out)+'\n')
f=float
if __name__=='__main__':render()
