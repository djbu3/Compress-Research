"""Printable tables from the scored caches. All raw values in results/."""
from utils8 import *
content=[]
add=content.append
def num(x):return '—' if x in ('',None) else f'{float(x):,.2f}'
def pc(x):return '—' if x in ('',None) else num(100*float(x))
def get(f):return rows('results/'+f+'.csv')
def tab(labels,data):
    s=['| '+' | '.join(labels.split('/'))+' |','|---'+'|---:'*labels.count('/')+'|']
    for r in data:
        assert len(r)==labels.count('/')+1,(labels,r)
        s.append('| '+' | '.join(map(str,r))+' |')
    add('\n'.join(s))
def fmt(r,fields):
    return [(num if f.startswith('#') else str if f.startswith('_') else pc)(r[f.lstrip('#_')]) for f in fields.split()]
def tbl(name,labels,fields,where=lambda r:True):
    tab(labels,[fmt(r,fields) for r in get(name) if where(r)])
def ci(r):return f"{pc(r['delta'])} [{pc(r['lo'])}, {pc(r['hi'])}]"
def frontier(d,score,cost):
    return [x['policy'] for x in d if not any(float(y[score])>=float(x[score]) and float(y[cost])<=float(x[cost]) and (float(y[score])>float(x[score]) or float(y[cost])<float(x[cost])) for y in d)]
add('''# Measurements and controls
Values are percentages except counts, times, costs and metrics labeled otherwise. The scripts store unrounded proportions in [the tables](results/). An em dash means inapplicable. Independent units are sentences, dyads or generated graphs. Repeated views of one unit are paired. Percentile intervals resample paired units 10,000 times with seed 86171. No adjustment for the exploratory comparisons. These intervals condition on frozen fits and observed traffic.

## 1 · Fresh relationship evidence

All marks are supplied. The child has to point to the parent. Coverage is the fraction with two admissible endpoints. In the blind event reading it is the fraction with directly supported direction, or inferred direction as well for the relaxed sensitivity. Source is accuracy against the released relation. Direct labels and Direct reader restrict to articles judged direct by the independent reader, then grade against the release and reader respectively. The two disagreed once per sample. No label was silently changed.''')
tbl('orient','Panel/Method/N/Hits/Coverage/Source/Direct N/Direct labels/Direct reader','_panel _method _n _hits coverage correct _direct_n direct_labels direct_read')
add('''The event writer is evaluated twice. The blinded prose reading tests what the text expresses. Readback is automatic extraction from that prose. A typed row is correct only if the returned names, order and relation match. Complete adds sign and, for the controlled reports, explicit month. The natural target is one kinship fact. Other dates and incidental biographical claims are outside it. The status of the kin relation is coded as asserted by the reference. The cue is a specialized direction control.''')
for p in ['natural','confirmation','simple','paraphrase','glossary','opaque']:
    add('### '+dict(natural='First 72 natural sentences',confirmation='48 new sentences after the format change',simple='36 controlled reports',paraphrase='Same facts in paraphrases',glossary='24 reports with a legend',opaque='Same reports without a legend')[p])
    tbl('language','Method/Valid pair/Direction/Type/Typed pair/Month/Sign/Complete/Unknown type','_method valid direction type_ok typed time sign complete abstain',lambda r:r['panel']==p and (p in ['natural','confirmation'] or r['method']!='cue'))
add('In the opaque condition, correct type means returning unknown. Literal copies of opaque words can be useful yet are not recognized as explicit abstention by that score. Direction is merely the generated endpoint order on this view. No ungrounded role counts as complete. Hand and tiny share an explicit month parser. See [language protocols](plans/LANGUAGE.md), [format change](plans/REPAIR.md) and [controls](natural/CONTROLS.md).')
add('### Do confidence scores reflect correctness?')
tbl('calibration','Panel/Reader/Signal/Nonmissing N/Typed correct/Mean score/Brier/ECE/AUC','_panel _method _proxy _n prevalence forecast #brier #ece #auc',lambda r:r['panel'] in ['natural','confirmation'])
add('Confidence and geometric mean emitted-token probability (logconf) are proxies. The calibration target here is the typed pair. The tiny and NLI scores were designed for different events. Brier and ECE use the displayed probability proxy as-is, with ten fixed-width bins for ECE. AUC credits ties by one half. Missing self-reports are excluded here but performance counts all failures.')
add('''## 2 · Can the right history be revised?

The first graph design admits perfect undirected paths. Use [the independent counterexample](analysis/SYNTH_AUDIT.md) to interpret it. The repaired design has two roots per graph, three binary decisions and eight legal destinations per root. There are 128 new held-out graphs with 28 edges each. Each graph undergoes three paired conditions. Exact is orientation of individual records. Full is all required edges present, path is exact traversal. Forced uses the known two-child constraint with lexical tie breaking. Blind erases direction and uses that same constraint. Bytes are mean serialized storage over four waiting intervals. Raw source includes observations, provisional metadata and notices. Packed retains the minimal binary map, serialized as hex.''')
tbl('forks','Policy/Exact/Full/Path/Forced/Blind/Chosen/Bytes/Zlib bytes/Write ms/Query µs','_policy exact any_support paths forced blind selected #avgbytes #zavg #ms_write #us_query',lambda r:r['regime']=='base')
add('All 6,912 fork trajectories were independently replayed for full token pricing. Every target costs 52 tokens, making the budget cutoffs just as uninformative as on the chains. The [reprice file](results/fork_tokens.csv) includes each method in every condition.')
tbl('fork_tokens','Policy/Initial tokens/Mean waiting tokens/Final tokens/48 tokens/96 tokens','_policy #tok0 #avgtokens #tokfinal path48 path96',lambda r:r['view']=='base')
add('### Matched changes in exact binding and paths')
a=get('fork_paired')
tab('Case/Policy vs immediate/Binding pp [95%]/Path pp [95%]/Forced pp [95%]',[[v,k]+[ci(next(r for r in a if (r['regime'],r['ref'],r['policy'],r['metric'])==(v,'always',k,m))) for m in ('exact','paths','forced')] for v in ['base','named','bad'] for k in ['packed','learn9','confidence']])
add('### Original chains · persistence and cost')
tbl('sim','Policy/Correct edges/Initial bytes/Final bytes/Mean bytes/Zlib mean/Mean tokens/Final tokens/Write ms/Query µs','_policy exact #b0 #bfinal #avgbytes #zavg #avgtokens #tokfinal #ms_write #us_query',lambda r:r['regime']=='base')
add('The temporal average excludes the terminal snapshot. Compression is per snapshot with zlib level 6. All exact chain paths cost 52 emitted tokens, making 48 and 96 trivial cutoffs. These figures do not identify a useful ranking budget. [Session and policy summaries](results/sim.csv).')
d=get('sim')
tab('Scenario/Immediate/Retain map/Fixed two/Confidence/Channel/Error model/Gain model',[[v]+[pc(next(r['exact'] for r in d if r['policy']==k and r['regime']==v)) for k in ['always','packed','wait2','confidence','channel','error','learn9']] for v in dict.fromkeys(q['regime'] for q in d)])
add('### Which risks are predictable?')
tbl('cells','Tracked/Confident score/N/Initially correct/After update/Receipt/Gain pp/Forecast pp','_track conf _n initial later received gain pred_gain',lambda r:r['regime']=='base')
tbl('gain_cal','Regime or reader/N/Forecast pp/Observed pp/Weighted absolute bin error pp/Net MSE','_dataset _n prediction observed mae_bins #mse')
add('Each exact predicted value defines one bin. Net gains take values −1, 0 and 1. AUC below measures ranking only. Error is wrong at entry. Rescue means retaining the map turned an otherwise wrong binding into a correct one. The raw [risk file](results/risk.csv) also computes mismatched-proxy scores, which have no claim to probability calibration.')
tab('Signal/Sim error AUC/Sim rescue AUC/Text error AUC/Text rescue AUC',[[k]+[num(next(r['auc'] for r in a if r['signal']==k and r['target']==y)) for a in [[r for r in get('risk') if r['regime']=='base'],[r for r in get('external_cal') if r['method']=='slots' and r['vis']=='mix']] for y in ['error','rescue']] for k in ['conf','disagree','track','pred_err','pred_gain']])
add('### Stopping with and without prior reconciliation')
tbl('stopping','Signal/Rule/Binding/Path/Forced/Bytes/Map rounds/Write ms','_view _policy exact paths forced #avgbytes #wait #ms',lambda r:r['view']=='base' or r['policy'] in ('first','revise','early','early_revise','fit0.02','bad_oracle'))
add('Another 128 independent fork worlds. Learned early reconciliation uses development statistics to reverse the provisional guess for low-confidence disagreements. Known uses the true base prior. Known and fitted stopping rules optimize a unit of logical waiting. Extra flag and deadline costs can offset the savings. The bad oracle knows that the late channel is unreliable. See [all exact decisions](results/exact.csv).')
add('''## 3 · Natural text with controlled later information

The first 72 articles are each shown intact and with most context hidden. The badge, timing and later message are experimental controls. Credit here is for direction alone. A right guess on redacted material is not evidence that the original fact was available. Prices apply to one 72-item batch with independent positional record keys. All costs below omit upstream extraction already counted in the model table.''')
a=get('external')
tab('Rule/Initial/After/Gain pp [95%]/Rescued/Harmed/Mean bytes/Mean tokens',[[r['policy'],pc(r['initial']),pc(r['final']),ci(r)]+fmt(r,'helped harmed #avgbytes #avgtokens') for r in a if r['method']=='slots' and r['vis']=='mix' and r['scope']=='all'])
tbl('external','Reader/View/Rule/Initial/Final/Improved/Hurt','_method _vis _policy initial final helped harmed',lambda r:r['scope']=='all' and r['policy'] in ('packed','learn9') and r['vis']!='mix')
add('Original, slots and kin_nli receive different initial guesses and different later messages. Compare rules within a stream. The [named notice control](results/named_control.csv) reproduced the mapped outcome for all 456 replays. Matched direct-evidence rows are in [external.csv](results/external.csv). Their costs are for the full batch. The extra [repair-only guard](results/guard.csv) follows review of the mistakes and is exploratory.')
add('### Separately authored evidence, no artificial badge')
tbl('repeated','Rule/Dyads/Binding/Direct review/Entry bytes/Final bytes/Final tokens/Gain pp/Low pp/High pp','_policy _pairs correct reviewed #b0 #b1 #tokens delta lo hi')
add('Both presentation orders were scored. The label-based gain comes from a single pair. A direct direction was identifiable for at least one sentence on 10 of 12 pairs. Both orders are correct on that subset for every rule. The paired interval includes zero. [Individual directions](results/repeated_rows.csv).')
add('## 4 · Metadata and Pareto sets')
tbl('observed_codec','Rule/Active N/Share/Selective bytes/All bytes/Free selector bytes/Bits per edge','_policy #m rate #select_bytes #all_bytes #free_mask_bytes #bits_per_row',lambda r:r['panel']=='batch1536' and r['policy']!='gap')
add('This size-only comparison concatenates 64 initial groups for coding. Using the external membership set for free is an optimistic bound. Actual replay uses JSON or a hexadecimal mask. [Codec sweep](results/codec.csv).')
for file,condition,metric in [('sim','base','exact'),('forks','base','paths'),('forks','bad','paths'),('external','slots','final')]:
    sub=[r for r in get(file) if (r['regime']==condition if file!='external' else r['method']==condition and r['vis']=='mix' and r['scope']=='all')]
    add('• '+file+' / '+condition+' / '+metric+' with mean bytes gives **'+', '.join(frontier(sub,metric,'avgbytes'))+'**. With mean zlib bytes the frontier is **'+', '.join(frontier(sub,metric,'zavg'))+'**.')
add('These frontiers pair correctness with per-history storage. They exclude global parameters, model inference and selection tables. Exact ties are retained. Consult the full cost columns before making a deployment choice.')
add('## 5 · Measured Qwen inference')
tbl('usage','Format/Requests/Input tokens/Output tokens/Truncated/Batch s/Mean output bytes','_kind _requests _inputs _outputs _trunc #wall #output_bytes',lambda r:r['panel']=='all')
add('Batch times exclude initialization. A natural subtotal in [usage.csv](results/usage.csv) is prorated by batch membership. Prose readout is an additional model pass. Generation was on the private Spark. The non-generative CPU timings and replay commands are in [Reproduction](REPRODUCE.md).')
Path('RESULTS.md').write_text('\n\n'.join(content)+'\n')
