from pathlib import Path
import csv,statistics
def load(key):return list(csv.DictReader(open('tables/'+key+'.csv')))
def index(key):return {r['method']:r for r in load(key) if r.get('kind','positive')=='positive'}
p=index('pair');d=index('dense');v=index('live_summary');c=index('maintenance')
def tab(names,rows):
    return '\n'+'| '+' | '.join(names)+' |\n|:--|'+'--:|'*(len(names)-1)+'\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in rows)+'\n'
def val(r,keys,n=2):return [f'{float(r[k]):,.{n}f}' for k in keys.split()]
cap='E0 E1-50 E2-50 E3-50 E4-50 E5R-50 E5-50 Graph-50 Pre-50 shuffle-50 short-50 novel-50 Long-50 Mass-50 MassRisk-50 Unpriced-50 E2A-50 E3A-50 AtomExtra-50 Prop-50 Absent-50 E2-all E2A-all Joint Atomic Raw'.split()
data='''# What survived and what could be retrieved

The 45 configurations use 202 updates across seven previously examined LoCoMo histories and 1,001 positive demands. Each history gets equal weight. Percentages refer to complete required evidence except for the fractional and conflict columns. Names ending in 25, 50 or 85 denote a per-session allowance relative to the event draft, with unused space allowed. Storage grows without a global cap. The two all-repair variants buy every positive verifier decision. See [definitions](EXPERIMENTS.md) for the controls.

## Main comparison

The first three delivery columns report complete evidence in the first 128, 256 and 512 tokens of the pair ranking. The last column uses the independently evaluated singleton E5-small-v2 retriever. The embedding model E5 is unrelated to the adaptive policy E5. Comparison to the earlier 51.76 and 60.28 event and atomic results would mix different retrieval configurations.
'''
data+=tab(['Policy','Tokens','Full','128','256','512','Dense 256'],([k]+val(p[k],'tokens',0)+val(p[k],'full b128 b256 b512')+val(d[k],'b256') for k in cap))
data+='''Raw in all uniform tables factors dates. The reversible speaker encoding additionally lowers raw to 17,907 tokens and 26,882 bytes. It yields identical records at every update. [Switch codec steps](tables/switch_steps.csv). Joint is the literal union of both independent writers, with both generation costs charged. It is distinct from the older JG optimizer.

## Paired changes

Each cell gives the history mean difference in percentage points, followed by a paired history bootstrap interval. There are only seven paired units. Intervals describe sensitivity to weighting those histories, with no adjustment for exploratory comparisons. Identical intervals at zero mean all seven observed differences are zero. This does not show population equivalence.
'''
ci={(x['method'],x['ref'],x['metric']):x for x in load('pair_paired')}
def diff(k,r,m):
    z=ci[k,r,m];return '{:+.2f} [{:+.2f}, {:+.2f}]'.format(*(float(z[a]) for a in ['diff','lo','hi']))
pairs=[('E3-50','E0'),('E2-50','E1-50'),('E3-50','E1-50'),('E4-50','E3-50'),('E5-50','E3-50'),('E5-50','E5R-50'),('E5-50','E0'),('Graph-50','E3-50'),('Graph-50','E1-50'),('Graph-50','Long-50'),('Long-50','E3-50'),('Long-50','Mass-50'),('Mass-50','E0'),('MassRisk-50','Mass-50'),('E2A-50','Long-50'),('Prop-50','Absent-50'),('E2A-25','Atomic')]
data+=tab(['Policy','Reference','Full Δ [95%]','256 Δ [95%]'],([k,r,diff(k,r,'full'),diff(k,r,'b256')] for k,r in pairs))
data+='''## Delivery intervention

Each row compares mixed memory with E0. We kept the actual ranking, suppressed repaired passages after ranking, then refilled 256 tokens with original events in their new order. Filtered delivery tests the direct effect of occupying the prefix, conditional on the new order. It leaves any effects of lexical competition and new adjacent pairs in place. A recovered loss is one previously successful delivery restored by that intervention. Gains and losses here are pooled counts. The last two columns count newly complete memories and how many of those delivered complete evidence. They can be much smaller than all retrieval gains because many rank changes concern already-preserved evidence.
'''
data+=tab(['Policy','Extra tokens','Filtered %','Actual %','Gains','Losses','Recovered','New full','Delivered'],([r['k']]+val(r,'extras filtered mixed')+val(r,'gains losses recovered new_full delivered',0) for r in load('intervention') if r['mode']=='pair'))
data+='''## Online maintenance and retrieval

All 4B and 8B logical input plus output tokens per update count, including prefixes reused in batches. The time columns G and V are amortized batch shares in ms, excluding cold starts. CPU ms measures the local state update with generator and checker outputs cached. Retrieval is median live milliseconds after index build on 56 calls per listed policy, including question processing, cross-encoding, ranking and packing. These are component measurements. We did not measure serial interactive write latency on an isolated user session. Bytes are the compressed deployment snapshot, including its length field. The pair index is rebuilt from the snapshot. See [timing](tables/live_summary.csv) and [shared model sizes](tables/maintenance.csv) for additional costs.
'''
data+=tab(['Policy','Bytes','Gen tok','Check tok','G ms','V ms','CPU ms','Query ms'],([k]+val(p[k],'deployed',0)+val(c[k],'gen_tok check_tok gen_ms check_ms',0)+val(c[k],'policy_ms')+val(v[k],'median') for k in cap if k in v))
data+='''## Acquisition and distortion

First counts success at the first eligible update. Never counts demands without success at any eligible update. Lost means earlier success followed by final failure. Retention conditions on immediate success with a later observation. Conflict includes any failed full route system with a conflicting premise. Partial is a fraction strictly between zero and one and can intersect conflict. Fraction is the highest supported premise fraction across alternatives. Stored miss is supported at rest but incomplete at 256. Masked means a prefix passed despite an incomplete full state, e.g. an incompatible record fell outside the prefix.
'''
data+=tab(['Policy','First','Never','Lost','Retention','Conflict','Fraction','Stored miss','Masked'],([k]+val(p[k],'acq never lost retained conflict frac_full stored_miss masked') for k in cap))
data+='''## Complete grid and Pareto comparisons

An asterisk marks nondominance when minimizing serialized text size while maximizing full and 256-token delivery. Near-ties at slightly different sizes can both qualify. The last column is full percentage points per 1,000 stored tokens averaged over histories. It is a descriptive ratio and does not estimate marginal efficiency. [Pair scores](tables/pair.csv) and [dense scores](tables/dense.csv) also report frontiers using deployed bytes and a comparison with both costs plus logical model tokens per update. Dense indexes count every key. The speaker-switch codec has identical quality to the raw row at lower cost, so it replaces the raw point when allowed.
'''
data+=tab(['Policy','Tokens','Full','@1','@3','@5','@10','@20','128','256','512','1,000','Full/1k'],([k+(' ★' if r['front_text']=='1' else '')]+val(r,'tokens',0)+val(r,'full k1 k3 k5 k10 k20 b128 b256 b512 b1000 ratio') for k,r in sorted(p.items(),key=lambda x:float(x[1]['tokens']))))
data+='''## Foils and audit uncertainty

The separate negative rows measure support for annotated adverse claims. A lower support rate is better. A foil is neither a request to answer the question nor evidence of a model's ability to abstain. The study excludes ambiguous and unlabelled cases in accordance with the earlier panel.
'''
n={r['method']:r for r in load('pair') if r['kind']=='negative'}
data+=tab(['Policy','Foil support in memory','Foil support at 256'],([k]+val(n[k],'full b256') for k in ['E0','E1-50','E3-50','E5-50','Atomic','Raw']))
data+='''Read the [audit limits](EXPERIMENTS.md) alongside the results. These estimates use prior signed semantic judgments on unchanged text. The sampling intervals above exclude annotation uncertainty. All underlying numbers are in the private CSV and compressed per-question files.'''
Path('RESULTS.md').write_text(data+'\n')
