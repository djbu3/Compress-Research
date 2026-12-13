from pathlib import Path
import csv
def get(p):return list(csv.DictReader(open(p+'.csv')))
def fmt(x):
    if isinstance(x,str):return x
    if isinstance(x,int):return f'{x:,}'
    return f'{float(x):.2f}'
def vv(r,k):return float(r[k])
def v(r,s):return [vv(r,k) for k in s.split()]
def interval(r,k='mean'):return f"{vv(r,k):+.2f} [{vv(r,'lo'):+.2f}, {vv(r,'hi'):+.2f}]"
out=[]
def par(s):out.append(s.strip())
def tab(title,rows):
    header=title.split('|');body=['| '+' | '.join(header)+' |','|---|'+'---:|'*(len(header)-1)]
    for row in rows:
        assert len(row)==len(header)
        body.append('| '+' | '.join(map(fmt,row))+' |')
    out.append('\n'.join(body))
par("""# Results and decision frontiers

[Decision](FINDING.md) · [Interactive explorer](EXPLORER.html) · [All 496 configurations](tables/matched_frontiers.csv) · [Paired effects](tables/effects.csv) · [Experimental record](EXPERIMENTS.md)

LoCoMo results are macro percentages over seven exposed histories, with 1,001 positive questions. Full means complete support in the entire retained state. k counts decoded records. B counts retrieved tokens. Storage is independent of both. Paired intervals resample histories. They are pointwise descriptive intervals in a retrospective study.

## 1. Same search, different memories

All rows here use lexical retrieval over within-date pairs followed by at most 32 MiniLM cross-encoder evaluations. D is the preselected diversity rule and P is the original density rule. Hard limits are applied to every updated state. Uncapped entries can overflow 6,000. The digest, list and joint baselines at 1,000 use their own original capped writers.""")
f=get('tables/matched_frontiers')
def lookup(name,rank='lexpair32'):return next(r for r in f if r['name']==name and r['rank']==rank)
chosen=[('B1p_B','Digest 1k'),('B1_B','List 1k'),('JG_B','Joint 1k'),('event-density-1000','Events P 1k')]
chosen+=[(a+'-diverse-'+str(c),a.title()+' D '+format(c,',')) for c in (1000,1500,3000,6000) for a in ('raw','atom','event')]
chosen+=[('B1_F','Patch'),('JG_F','Joint'),('event_all','Events'),('atom_all','Atomic'),('switch','Dialogue')]
tab('Memory|T|Full|k1|k3|k5|k10|k20|B128|B256|B512|B1000',[[label,round(vv(r,'tokens')),*v(r,'full k1 k3 k5 k10 k20 b128 b256 b512 b1000')] for n,label in chosen for r in [lookup(n)]])
par("""[Fresh capped scores including separate negative rows](tables/capce.csv) · [Uncapped archived results](tables/prior.csv) · [Per-history matched contrasts](tables/prior_effects.csv) · [Capped paired comparisons](tables/ce_effects.csv)

With this retriever, events versus direct patch gained **11.47 points [7.57, 15.58]** in complete preservation and **5.21 [2.00, 7.67]** in 256 delivery. The stronger dense shortlist of 96 gives an 8.21-point event advantage [6.06, 10.28] there. Atomic trails raw by 8.49 points [4.62, 12.72] with lexical top 32 and by 3.21 [0.60, 5.66] with dense top 96. Varying the retriever changes the apparent representation gap. The original headline methods are reconciled in [BASELINES](BASELINES.md).

## 2. Storage, maintenance and query costs

Each text is reversibly encoded using the same length-prefixed DEFLATE format. T is serialized text tokens before DEFLATE. UTF-8 and Pack are body byte counts. Key bytes are additional. Write is mean billed generation plus verification tokens per session. CE is scored units per question. Efficiency divides endpoint percentage points by thousands of stored text tokens. The values measure the distribution of required evidence in this sample. They cannot be read as a count of distinct facts per kilobyte.""")
sample=[(n,label,'lexpair32') for n,label in chosen if '-diverse-' not in n or n.startswith('event')]+[(a,label+' dense','pair96') for a,label in chosen[-3:]]
tab('Policy|T|UTF-8|Pack|Keys|Total packed|Write|CE|Full / 1k|B256 / 1k',[[label,*[round(vv(r,k)) for k in 'tokens utf8 wire key wire_plus_keys writer ce'.split()],*v(r,'full_per_1k delivered_per_1k')] for n,label,rank in sample for r in [lookup(n,rank)]])
par("""With identical packing, B1 costs 9,606 bytes versus 9,620 for events. A reduction in text tokens can vanish on disk. Normalized dialogue with a switch code costs 26,882 bytes, about 2.8 times the packed event stream. A 384-dimensional FP16 key takes 768 bytes. With the 96-unit dense alternative, event keys alone take about 272 KB. Query-side temporary structures are rebuilt from charged state. T excludes vectors because they are billed as actual bytes.

### Deployment measurements on the Spark

Warm, one query at a time, 56 queries per row. Load is the mean index and price preparation time after decoding. Search includes lexical scoring, tokenization, transformer scoring, ordering, expansion and context materialization. It excludes load, semantic evaluation and generation. The table compares single versus pair units at equal score-count upper bounds. Input tokens differ. Values are milliseconds except the CE token column and effect in percentage points.""")
a=get('tables/capce');e=get('tables/ce_effects')
rows=[]
for n,label in chosen[:16]:
    x,y=[next(r for r in a if r['kind']=='positive' and r['name']==n and r['unit']==u) for u in ['one','pair']]
    d=next(r for r in e if r['name']==n and r['base_unit']=='one' and r['cut']=='b256')
    rows.append([label,vv(x,'median'),*v(y,'median p95 load'),round(vv(y,'ce_tokens')),interval(d)])
tab('State|Single p50|Pair p50|Pair p95|Pair load|Pair CE tokens|Pair Δ B256 and 95% CI',rows)
par("""For the uncapped speaker-switch archive the previous warm lexical-pair run measured 10.07 ms median and 11.71 p95. The previous dense pair run measured 31.63 ms for raw, 16.75 for events and 15.41 for atoms at the median. [Timing sources](inputs/tables/report/live.csv). The event lexical pair latency without a cap was not collected in that earlier run.

### Pareto frontiers

A row is dominated if another row is no worse in every listed dimension and strictly better on at least one, within 10⁻⁷ absolute numerical tolerance. Each frontier maximizes full and B256. Frontiers describe observed point estimates, including repeated policies and near ties. None proves statistical dominance. The example set below restricts the search to the common lexical pair ranker. Mean sizes here do not turn an uncapped method into a strict-budget method.""")
sub=[r for r in f if r['rank']=='lexpair32']
def dominates(a,b):
    z=[vv(a,'wire_plus_keys')-vv(b,'wire_plus_keys'),vv(b,'full')-vv(a,'full'),vv(b,'b256')-vv(a,'b256')]
    return max(z)<1e-7 and min(z)<-1e-7
pareto=[r for r in sub if not any(dominates(s,r) for s in sub)]
tab('Pair frontier|Packed bytes|Full|B256',[[r['name'],round(vv(r,'wire_plus_keys')),*v(r,'full b256')] for r in sorted(pareto,key=lambda x:vv(x,'wire_plus_keys'))])
par("""The [uniform storage file](tables/matched_frontiers.csv) marks 22 rows on text size alone, 32 on UTF-8 plus keys, 35 on packed bytes plus keys and 153 when minimizing text, packed bytes, billed writer tokens, number of CE evaluations and presence of a dense query together. Use front_text, front_plain, front_wire and front_all respectively. The earlier front_bytes and front_compute mix native formats. [78 timed policies](tables/front_live.csv) additionally compare mean charged CE tokens and observed median latency. [2,170 payload checks](tables/payloads.csv) preserve the per-state sizes. Latency and CE count are distinct resource measures.

## 3. Hard-cap comparisons under the frozen singleton hybrid

Use the same arithmetic mean across the four caps within each history. Development used histories 26 and 30. Paired confidence intervals below are on seven other exposed histories, 20,000 draws, seed 971. Δ compares with diversity. No new rule passed the development gate.""")
e=get('tables/effects')
def effect(stage,p,cut):return next(r for r in e if r['phase']==stage and r['arm']=='event' and r['rank']=='hy' and r['cap']=='avg' and r['policy']==p and r['ref']=='diverse' and r['cut']==cut)
rows=[]
for p in 'diverse density neighbor prefix linear joint signed permuted day'.split():
    x,y,z,w=[effect(s,p,k) for s in ('dev','hold') for k in ('full','b256')]
    rows.append([p,*[vv(r,'value') for r in (x,y,z,w)],interval(z),interval(w)])
tab('Events|Dev full|Dev B256|Full|B256|Δ full|Δ B256',rows)
par("""Relative to the linear DP, signed adjacency changed mean B256 by −0.44 [−0.97, 0.03] with the hybrid, −0.52 [−1.35, 0.24] with E5 and −0.08 [−0.72, 0.56] with BM25. Exact optimization cannot correct a weak reward model. Prefix factoring alone saved 2.18% of uncapped event tokens and 4.37% of atomic tokens, while costing 1.42% more raw tokens on average. All decoded exactly. [Raw codec checks](tables/prefix_roundtrip.csv)

### Shared date versus line priorities

Twelve random priorities per history, averaged inside each history. Both store only what fits. Variable item costs and oversized groups can leave space unused.""")
rows=[]
for r in e:
    if r['phase']!='thin' or r['policy']!='cluster' or r['cut']!='full' or r['cap']=='avg':continue
    u=next(x for x in e if all(x[k]==r[k] for k in ('phase','arm','cap','policy')) and x['cut']=='b256')
    rows.append([r['arm']+' '+r['cap'],*v(r,'base value'),interval(r),*v(u,'base value'),interval(u)])
tab('State and cap|Line full|Date full|Δ full|Line B256|Date B256|Δ B256',rows)
par("""At raw 3,000, date priority used 2,793 tokens versus 2,996 for line priority. The random comparison supports a mechanism. The diverse content rule achieves 24.65% full and 19.15% B256 at that cap. The online curve predictor also missed its gate. Development reliability curves had mean absolute errors 2.22 and 3.44 points for raw date and singleton, versus 1.18 and 3.34 for linear. On events the corresponding errors were 2.30 and 2.55 versus 2.32 and 2.83. [Predictions](tables/pred_errors.csv). Under the expected date budgets event support exceeds raw at 1k and 3k. The empirical crossover is bracketed by 12k and 15k versus a 10k to 12k development prediction. [Curves](tables/break_even.csv)

## 4. What survived the timeline?

Acquired is support at the first eligible update. Historical is final support among initially supported cases with a subsequent update. Never means no eligible step ever supported the query. Lost means previously supported yet absent at the end. Never + lost + full = 100. Conflict at the endpoint is an overlapping flag. The documents can remain present while a newly arrived contradiction changes the judgment.""")
rows=[]
for r in get('tables/life'):
    if r['cap']=='0' or r['policy']=='diverse' and r['arm']=='event' or r['policy']=='density' and r['arm']=='event' and r['cap']=='1000':
        rows.append([' '.join(r[k] for k in ['arm','policy','cap']),*v(r,'acq retained never lost clash full')])
tab('0 means uncapped|Acquired|Historical|Never|Lost|Conflict|Full',rows)
par("""[Per-step E/M/C traces](tables/lifetime.csv) · [Loss attribution](tables/loss_mean.csv) · [Per-history results](tables/hold/by_history.csv) · [Failure examples](MECHANISM.md)

### Evaluation sensitivity

The 168 blind cards cover 56 questions across three policies. A secondary AI reading agreed on 161 binary judgments. On this sample, the first reader scored diversity, neighbor and signed at 16, 15 and 12 successes. The second scored 16, 17 and 13. The relative ordering of the first two flips. No human audit or new benchmark-wide independent relabeling was performed. All positive scores remain conditional on evidence quality. [Readers](tables/checks.csv) · [Design and adversarial controls](TESTBED.md)

The [additional regrade](tables/extra.csv) covers E5 joint and 96-singleton maxima outside the primary 496-row comparison. On uncapped events E5 joint delivered 52.24%. At a 6,000-token diversity cap E5 singles delivered 48.94%, with 297,838 bytes including keys.

The 334 eligible LoCoMo foil probes are separated in the negative rows of each summary. All four diversity event caps had 0% complete foil support under both the hybrid and lexical pair protocols. This is a narrow hallucination check. It does not measure the ability to abstain. No final answers were generated.

## 5. Other primary results

* [Signed delivery, controls and paired transfers](MECHANISM.md) covers the mechanism at fixed ranks, the mixture of gains and losses, the adaptive BM25 follow-up and the pair intervention. Full ten-cut scores are in [LoCoMo](tables/boolean_summary.csv), [LongMemEval-S](transfer/TABLES.md) and [HotpotQA](tables/hotpot_summary.csv).
* [Synthetic comparison](synthetic/README.md) includes exact optima, greedy, learning, uncertainty, runtime and the pair pruning control. At retrieval capacity three, optimizing delivery instead of storage gained 7.20 points delivered while sacrificing 12.38 points of storage support. A learned surrogate did not convincingly improve on simple shrinkage. [Robustness test](synthetic/TV.md).
* [Embedding geometry](tables/test/geometry_summary.csv) and [prediction checks](screens/README.md) document an actual pooling intervention and why cosine alone is unreliable for pricing compression.
* All simulation-only elapsed times in ranking summaries exclude query encoding. The first CPU pipeline is not a latency proxy for a deployed transformer. [Resource and scale estimates](SCALE-PLAN.md).""")
Path('RESULTS.md').write_text('\n\n'.join(out)+'\n')
