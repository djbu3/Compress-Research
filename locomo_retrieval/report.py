"""Rebuild the Markdown report from verified CSVs, without inference."""
import csv,json,sys
from pathlib import Path
def rows(name):return list(csv.DictReader(open('tables/'+name+'.csv')))
def read(name):return json.loads(Path(name).read_text())
def num(z):return f'{float(z):,.0f}' if z!='' else '—'
def rate(z):return f'{float(z):.2f}' if z!='' else '—'
def pair(x,y):return f'{x} / {y}'
def idx(data,*keys,**filters):return {tuple(r[k] for k in keys):r for r in data if all(r[k]==v for k,v in filters.items())}
def col(data,key='arm',**filters):return {k[0]:v for k,v in idx(data,key,**filters).items()}
out=[]
def say(text):out.append(text.strip()+'\n')
def tb(header,data):
    hdr=header.split('|')
    def row(a):
        a=list(a);assert len(a)==len(hdr),a
        return '| '+' | '.join(map(str,a))+' |'
    say('\n'.join([row(hdr),row(['---']+['---:']*(len(hdr)-1))]+[row(r) for r in data]))
arms='B1p_B B1_B JG_B B1_F JG_F raw'.split()
names=dict(zip(arms,['Digest · B','List · B','Joint greedy · B','Direct patch · F','Joint greedy · F','Raw dialogue']))
short=dict(zip(arms,['Digest','List','JG-B','Patch','JG-F','Raw']))
final='--preview' not in sys.argv
main=idx(rows('review/main'),'arm','cut')
agg=idx(rows('review/aggregate'),'cohort','arm','kind','category','cut')
cost=col(rows('cost'),cohort='comparison')
kcuts='full k1 k3 k5 k10 k20'.split()
bcuts='b64 b128 b256 b512 b1000'.split()
def rates(a,src,cols,metric='rate'):return [rate(src[a,k][metric]) for k in cols]
say("""
# What LoCoMo memories keep and retrieve

**Use the uncapped direct patch for short retrieval budgets.** It supplied all required facts for 38.27% of questions at five records and 38.57% at 256 tokens. Its packed index averaged 165,115 bytes per conversation. Joint greedy stored more evidence, but search often missed one or more required records. Raw dialogue preserved the most evidence and led at 1,000 retrieved tokens. Even the strongest short-budget result leaves most questions incomplete.

**Under a strict 1,000-token storage cap, the digest costs the least in bytes and maintenance tokens.** It preserved 9.88% of complete evidence sets. None of the capped memories is reliable for factual recall. Index vectors and offsets are charged separately in bytes. No final QA answers were generated and no memory algorithm was changed.

[Explore every comparison question](EVIDENCE.html) · [Evidence rows](tables/review/facts.csv) · [Reference sets](tables/panels.csv) · [All tables](tables/review/aggregate.csv) · [Reproduce](README.md) · [Run log](commands_run.txt)

## Complete evidence at retrieval

The seven previously exposed comparison histories contain 202 sessions and 1,001 eligible positive questions. Rates are percentages averaged equally across histories. **Full** means the whole stored state has a sufficient, uncontested set of facts. **FactRecallAll@k** requires one such set within the first k ranked passages alone. A partial answer premise earns zero. The primary judgments are explicit passage combinations from independent Codex readers. These are AI-assisted readings, with no human gold adjudication.
""")
tb('Stored memory|Full|@1|@3|@5|@10|@20',[[names[a],*rates(a,main,kcuts)] for a in arms])
say("""B is the original strict cap. F favors preservation and allows overflow. The capped list and digest rewrite their state. The direct patch edits the existing list. Joint greedy generates atoms and alternatives together, selects by coverage per token and bounds its online verification. The raw baseline appends the same original dialogue available to construction.

### Equal retrieved-token budgets

Each column caps the tokens returned to a caller. Whole records are taken in rank order until the first one cannot fit, even when that leaves room for a shorter later record. This rule can return no records or more than 20. The final two columns show the actual mean number of records at 256 tokens and the actual mean tokens at five records.
""")
tb('Memory|64|128|256|512|1,000|Records at 256|Tokens at @5',[[short[a],*rates(a,main,bcuts),rate(main[a,'b256']['mean_k']),num(main[a,'k5']['mean_tokens'])] for a in arms])
say("""The patch leads raw at 256 tokens by **6.15 points**. Raw leads at 1,000 by **7.64 points**. Five records give different amounts of text to different methods. The patch advantage over joint greedy narrows from 10.65 points at five records to 6.79 points at 256 tokens. Splitting long prose puts a line feed after each returned passage. This extra cost pushes two digest cases beyond 1,000 payload tokens even though the stored text fits.

### Uncertainty across histories

Each cell is the first method minus the second in percentage points with a descriptive 95% paired interval. I resampled seven whole histories in pairs 2,000 times with seed 17. Small samples, prior exposure, labels and a single construction run limit interpretation. The intervals do not include annotation uncertainty or adjust for multiple comparisons.
""")
pairwise=idx(rows('review/paired'),'left','right','cut',metric='rate')
def interval(a,b,k):
    r=pairwise[a,b,k]
    return f"{float(r['mean']):+.2f} [{float(r['lo']):+.2f}, {float(r['hi']):+.2f}]"
tb('Difference|Full|@5|@20|256 tokens|1,000 tokens',[[short[a]+' − '+short[b],*[interval(a,b,k) for k in ['full','k5','k20','b256','b1000']]] for a,b in [('B1_F','JG_F'),('B1_F','raw'),('B1_B','B1p_B')]])
say("""The ranking between the two direct capped methods remains uncertain. The list returned more complete evidence in short prefixes. The digest used fewer bytes and acquired more recent information.

## Where evidence is lost

The first three columns partition 1,001 questions per method. A conflict means explicit incompatible evidence blocks complete coverage on at least one route and no route succeeds. Some of these cases also lack other facts. The next columns count only **stored, complete** questions broken by the retrieval cutoff. The final two columns show how many of those misses could have fit under the same budget if the right records had been selected.
""")
depth=idx(rows('review/depth'),'arm','k')
width=idx(rows('review/budget_fit'),'arm','cut')
tb('Memory|Complete|Missing|Conflict|Lost @5|Lost @20|Fit within 5|Fit within 256 tokens',[[short[a],*[main[a,'full'][k] for k in ('complete','missing','distorted')],main[a,'k5']['retrieval_loss'],main[a,'k20']['retrieval_loss'],pair(depth[a,'5']['could_fit'],depth[a,'5']['stored_missed']),pair(width[a,'b256']['fit'],width[a,'b256']['fail'])] for a in arms])
say("""The fit check minimizes the union of records over alternative reviewed support combinations. It is an offline feasibility bound. It does not predict how often a new ranker will succeed. For raw dialogue, one stored conflict drops out at @20, yielding a locally complete retrieval despite conflicting full text. This explains why 997 − 491 + 1 yields 507 successes.

**The capped methods lose evidence before retrieval.** At @20 the digest and list expose every complete stored question, and JG-B misses just one. For JG-F, 358 of its 638 complete questions fail at @5. In 355 of those cases a sufficient set already fits within five records. The raw baseline has an even larger ranking problem.

### Fractional recovery

Each atom counts once within a route. I take the highest fraction of supported, uncontested atoms over eligible routes. This secondary metric depends on how claims are divided.
""")
tb('Memory|Full|@1|@3|@5|@10|@20|256 tokens|1,000 tokens',[[short[a],*rates(a,main,kcuts+['b256','b1000'],'fractional')] for a in arms])
say("""### Which questions need more context?

Cells show full preservation / FactRecallAll@5. The denominators count questions across the seven histories. For open-domain questions, the target is the personal premise present in dialogue. A premise may permit several conclusions.
""")
tb('Memory|Multi-hop · 172|Temporal · 180|Open · 71|Single-hop · 578',[[short[a],*[pair(*[rate(agg['comparison',a,'positive',cat,m]['rate']) for m in ['full','k5']]) for cat in '1234']] for a in arms])
say("""### Examples to inspect

Question numbers are zero-based within their history. Passage numbers and ranks are one-based. Use the [offline explorer](EVIDENCE.html) to inspect both the returned set and all reviewed alternatives.

- **Stored, missed by ranking.** In conv-42 q118, JG-F places the May cake at rank 3 and the coconut cream detail at rank 22. Even @20 is incomplete. The patch combines the facts in passage 46 at rank 1.
- **Joint support.** In conv-42 q99, patch passages 4 and 5 describe the festival plan and the producer review. One appears at rank 3, the other at 4. The digest lacks a complete route.
- **Partial evidence.** In conv-42 q115, one patch passage about drama is first. The separate preference for emotionally driven films ranks 31st.
- **Time distortion.** In conv-43 q37, the digest turns a relative reference to the previous week into an exact October date. In conv-48 q22, JG-F assigns the February 1 reporting date to an event described as occurring the previous day.
- **Source conflict.** In conv-50 q75, the raw May 1 shop statement is sixth. A May 16 statement dating the opening to the prior week is 30th. A smaller prefix hides the conflict.
- **Wrong recipient.** In conv-50 q163, a capped list says Calvin gave Dave a necklace. D4:24–26 describe Calvin receiving it from another artist. The altered statement ranks first for the foil.

## What persists across updates

The first three columns are **reviewed final preservation** by the session third in which a sufficient evidence route first became available. This is an age breakdown, with different question types in each third. The next two columns come from reading one adjacent pair of mid-history updates per conversation. Each pair samples 18 previously eligible questions plus up to six new ones by hash. Kept is conditional on already holding all facts. Acquired means complete at the first eligible session.
""")
age=idx(rows('review/age'),'arm','third',cut='full')
adj=col(rows('adjacent_summary'),method='review',cut='full')
charges=[r for f in Path('charges').glob('*.json') for r in read(f) if r['key'].startswith('eval/')]
tb('Memory|Early · 320|Middle · 311|Late · 370|Kept / held|Acquired / new|Unchanged / 202',[[short[a],*[rate(age[a,t]['review']) for t in ['early','middle','late']],pair(adj[a]['kept'],adj[a]['prior']),pair(adj[a]['acquired'],adj[a]['new']),sum(r['digest']==r['previous'] for r in charges if r['key'].split('/')[1]==a)] for a in arms])
say("""The capped list retained all 23 previously complete sample items but added none of 33 newly eligible ones. It committed an identical memory on 156 of 202 updates, and 164 proposals exceeded the cap. The digest had 43 oversized proposals. High conditional retention can reward a memory that stops learning. The sample comprises just seven transitions and two observed losses across all six arms. Use it to check acquisition, with little power to estimate rare drops.

### Full chronological series from the independent automatic verifier

The same automatic verifier scores every successive state, including the endpoint of each series. Rates below are equal-history percentages. Held pairs pool transitions where the previous state was complete. At +5 and +10 the denominator is questions complete at first eligibility with enough follow-up. These rates permit intervening drops. Never and lost count questions never scored complete, and questions once scored complete but incomplete at the end.
""")
if final:
    life=col(rows('auto/life'))
    tb('Memory|Acquired %|Retained %|Kept / held pairs|+5 %|+10 %|Never|Lost at end|Final %',[[short[a],rate(r['rate_first']),rate(r['rate_kept_pairs']),pair(r['kept_pairs'],r['held_pairs']),rate(r['rate_h5_kept']),rate(r['rate_h10_kept']),r['never'],r['lost'],rate(r['rate_at_end'])] for a in arms for r in [life[a]]])
    agreement=col(rows('adjacent_agreement'),key='state',cut='full')
    say(f"""On the reviewed mid-history pairs the model detected {agreement['10']['both']} of {agreement['10']['review']} observed losses and marked {agreement['10']['auto']} in total. It agreed on {agreement['new']['both']} of {agreement['new']['review']} reviewed acquisitions and marked {agreement['new']['auto']} in total. These automated estimates can be optimistic, particularly for the digest. Endpoint reliability is quantified below. [Question histories](tables/auto/lifetimes.csv) · [Every session and cutoff](tables/auto/session.csv) · [Transition audit](tables/adjacent_agreement.csv)""")
say("""
## What the system has to store

Endpoint means per conversation. Text tokens sum the original lines without newline separators. Serialized tokens count the exact committed string with dates, speakers, delimiters and all embedded metadata. The packed deployment file holds the original UTF-8 once, 768 bytes of FP16 embedding per passage, four bytes per byte offset and a 16-byte header. The shared model and tokenizer are common fixed installation costs. No QA, source sidecar, ledger, free retrieval keys or previous memories are present in that file.
""")
tb('Memory|Text tokens|Serialized tokens|UTF-8 B|Passages|Key B|Other B|Total B|% of raw',[[short[a],*[num(cost[a][f]) for f in ['text_tokens','tokens','text_bytes','n','key_bytes','meta_bytes','total_bytes']],rate(100*float(cost[a]['total_bytes'])/float(cost['raw']['total_bytes']))] for a in arms])
say("""All 606 comparison commits under the text cap passed exact tokenization. The cap covers serialized language tokens. It does not cap the binary index. JG-B averages fewer text bytes than the digest yet uses nearly three times the total bytes because of its many short passages. Packing the index is a strict cost even when vectors can be recomputed elsewhere.

### Maintenance and query latency

Prior construction on the DGX Spark used Qwen3-4B-Instruct-2507-FP8, 35 concurrent chains and one generation call per comparison update. The table charges every logical request including discarded proposals, shared calls, and online verification. Generation and audit counts cover 202 updates per arm. The median and 95th percentile update times reflect that original load. They exclude this diagnostic. Raw ingestion required no model generation and had no measured writer latency.
""")
tb('Memory|Gen in / out|Audit calls|Audit in / out|Tokens per update|Writer p50 / p95 s',[[short[a],pair(num(d['gen_in']),num(d['gen_out'])),d['ver'],pair(num(d['ver_in']),num(d['ver_out'])),num(d['maintenance_per_update']),pair(rate(d['construct50_s']),rate(d['construct95_s']))] for a in arms for d in [cost[a]]])
say("""I replayed incremental indexing separately, reusing only unchanged passages from the immediately previous index. Query latency includes encoding the original question, exhaustive ranking, budget stops and payload selection from an already loaded index. The CPU was an Intel Core i7-7500U, one thread. Each comparison method served 1,489 questions without a query cache. Load and index refresh are separate from lookup. All times below are milliseconds.
""")
tb('Memory|Mean refresh|Refresh p95|Mean load|Query p50|Query p95|Rank p50|Rank p95',[[short[a],*[rate(cost[a][k]) for k in ['index_per_update_ms','index_latency95_ms','load_ms','query50_ms','query95_ms','rank50_ms','rank95_ms']]] for a in arms])
say("""Question encoding dominates this local workload. Tiny differences in median latency are sensitive to CPU load. Retrieval needs no per-query semantic verification or LLM call. [Every update and memory size](tables/storage.csv) · [Costs by method](tables/cost.csv) · [Per-history costs](tables/cost_per_conv.csv)

## Which tradeoffs survive comparison?

Methods on a frontier have no observed competitor at least as good on every listed dimension and strictly better on one. Size uses packed bytes. The middle view also maximizes full preservation. The final view additionally minimizes maintenance tokens per update and mean refresh time. See [all frontiers and dominators](tables/review/pareto.csv) for serialized-token and p95 query variants. These are observed means with no allowance for uncertainty.
""")
front=rows('review/pareto')
def surviving(k,view):
    good={r['arm'] for r in front if r['cut']==k and r['view']==view and r['pareto']=='1'}
    return ', '.join(short[a] for a in arms if a in good)
tb('Retrieval target|Bytes and recall|Add full preservation|Add maintenance',[[k,*[surviving(k,v) for v in ('bytes_recall','bytes_preservation_recall','with_maintenance')]] for k in kcuts+bcuts])
say("""**Decision.** For a short evidence window, keep the direct patch as the practical compressed baseline. It needs about 40% of JG-F’s index bytes and 39% of its maintenance tokens. When preservation outweighs storage and retrieved context is plentiful, use raw dialogue. JG-F is an intermediate choice when its extra ten preservation points over the patch justify the added cost. Within the text cap, prefer the digest for cheaper, fresher summaries. The capped list can be useful for older facts but fails to absorb later ones.

**Next experiment, unrun.** Keep the exact stored states frozen. On development histories test question-only reranking plus a small allowance for adjacent records against plain dense search at 256 and 512 tokens. Charge all returned neighbors and any new keys. Include raw and both uncapped memories. Measure whether it recovers split evidence at unchanged payload cost. For the 1,000-token cap, the next construction experiment should address oversized updates and new-fact admission first. No optimizer can select a passage absent from storage. The current comparison does not establish the effect of a new ranker or prove a universal lower bound on compression.
""")
say("""
## Reliability and exclusions

The facts come from LoCoMo questions, reference answers, original citations and checked surrounding dialogue. Independent reference authors corrected malformed citations, used alternatives where available, and wrote an exclusion reason when the full answer lacked textual support. The 1,986 original questions include 1,354 eligible positives, 186 exclusions and 446 adversarial items. Of the positives, 151 have alternative premise sets. The comparison split has 119 such questions, 154 exclusions and 334 foils. Two development foils with no concrete proposition were excluded from affirmative-foil testing. The underlying dialogue is text-only, omitting 1,226 captions consistently.

An independent check on 100 hash-selected positives found 79 with unqualified support and 21 with caveats, including two development references with material gaps. The others include open inference or indirect evidence. Reviewers also revisited all 186 exclusions. One item, conv-44 q56, could be reinstated if the last explicit housing status is assumed to persist. Forty-seven other exclusions were borderline. Twenty-six exclusion checks were self-rechecks. The locked panel is unchanged. The [sensitivity table](tables/review/sensitivity.csv) varies the scoring assumptions.

### Sensitivity of FactRecallAll@5

The last column counts every excluded ordinary reference as a failure. This is a conservative denominator check. The first-route column disallows other acceptable routes. The final conclusions about the patch and the capped methods survive these checks.
""")
sens=idx(rows('review/sensitivity'),'arm','sample',cut='k5')
tb('Memory|Primary · 1,001|Omit flagged · 984|No open · 930|First route · 1,001|All ordinary · 1,155',[[short[a],rate(main[a,'k5']['rate']),*[rate(sens[a,m]['rate']) for m in ('omit_flagged','no_open','first_route','every_ordinary')]] for a in arms])
say("""Three Codex agents read memory packets with method names hidden. Each reference author and primary evidence reader were different for a given history. The primary readers marked **all** visible supporting combinations they found, plus incompatible spans, without seeing rankings or automated decisions. An atom is present only if all passages of a marked witness are visible. A question succeeds if any eligible conjunction is complete and uncontested. The same passages may support several facts. Absent information leaves a gap. Neither IDs, tags, entity overlap nor similarity grant evidence. Date headers normally date a report. Plans, completed events, reporting times and inferred event times are distinguished.

These readings are fallible. The agents share a model family and workspace, had some prior exposure in the construction study, and formatting can reveal method identity. The procedural separation does not provide human review or independent replication. Raw memory missed three positive sets in the review and contained one conflict. Searching for exactly repeated marked spans in the other endpoint memories changed two full-memory decisions out of 6,006 and zero @5 decisions. [Changed cases](tables/review/exact_changes.csv) are retained as a sensitivity analysis.

A second Codex reader saw only the actual returned text and the required claims for 168 post-hoc cases, sampled once per method, history, cutoff and completeness class. Agreement on complete versus incomplete was 81/84 at @5 (κ 0.929) and 80/84 at 256 tokens (κ 0.905). All seven disagreements were original positives marked insufficient in the isolated reading. Attribution, scope and timing were common issues. These balanced-sample proportions do not estimate population accuracy. [Reasons](tables/subsets.csv) · [Sample plan](subsets.py)

### Independent automatic verifier

All states were also scored with the same independent classifier, including intermediate updates for which no complete manual reading exists. The first pass evaluates every distinct within-history atom and passage pair using a DistilRoBERTa NLI model. NLI, lexical overlap and audit-only embeddings nominate single passages and groups of two or three. A separate Qwen3-8B-FP8 verifier sees the claim and those texts, with no question, gold answer field, source identifiers or retrieval ranks. It emits exactly one constrained label token. Conditional scores of at least 0.75 for entailment or 0.95 for contradiction are required. Other cases are insufficient. These thresholds are uncalibrated. The automation can miss distant support and accept underspecified statements.

The original hash sample contains 20 positive questions and four foils per comparison history, each read across six methods before comparison to automatic scores. Atom rows include foil propositions. Precision and recall treat reader-complete as the reference class. κ is binary Cohen agreement. Full three-way confusion matrices and method-level errors are in [reliability.csv](tables/reliability.csv).
""")
if final:
    reliability=idx(rows('reliability'),'panel','unit','cut',arm='all')
    tb('Panel and unit|Cut|n|TP|FP|FN|TN|Precision %|Recall %|κ',[[p+' '+u,m,r['n'],*[r[k] for k in ('true_positive','false_positive','false_negative','true_negative')],*[rate(r[k]) for k in ('precision','recall','kappa')]] for p in ('sample','all') for u,m in [('atom','full'),('positive','full'),('positive','k5'),('positive','b256'),('positive','k20'),('negative','full')] for r in [reliability[p,u,m]]])
    auto=idx(rows('auto/main'),'arm','cut')
    say("""**The classifier overcredits incomplete evidence.** In the original question sample it accepted 89 of the @5 failures and missed seven successes. Its @5 precision was 59.17%. Across all 6,006 positive question and method pairs, it detected none of the 16 full-state conflicts as conflicts. It marked the conv-43 conference date as supported and credited the conv-42 cake question before the frosting detail appeared. It accepted 396 of 2,004 foil cases and missed the only foil credited in the primary reading. Do not use it alone to estimate distortion, foil support or the absolute level of historical preservation.

**Method dependence.** These cells show reviewed / automatic percentages for the same final states. The automatic check overestimates full preservation in each compressed memory and underestimates it in raw dialogue. The automatic pass shares the reference definitions, but it makes its own evidence judgments. Use the reviewed comparison for decisions. Automated survival and recovery can also move when a different eligible evidence route becomes available.""")
    tb('Memory|Full|@5|@20|256 tokens',[[short[a],*[pair(rate(main[a,m]['rate']),rate(auto[a,m]['rate'])) for m in ('full','k5','k20','b256')]] for a in arms])
say("""### Adversarial and unsupported questions

The 334 comparison foils are evaluated separately for affirmative support. Explicit conflict means the stored text is incompatible with the *foil*, which can be desirable. Silence does not prove a foil false. Some altered questions can still overlap genuine statements. These are counts of supported propositions, without an answer or abstention judge.
""")
foil=idx(rows('review/foils'),'arm','cut')
tb('Memory|Full|@1|@3|@5|@10|@20|256 tokens|Conflicts in full',[[short[a],*[foil[a,k]['yes'] for k in kcuts+['b256']],foil[a,'full']['conflict']] for a in arms])
say("""Only the capped list supports a comparison foil, the conv-50 q163 attribution problem above. The original text does not support the altered claim. A question lacking sufficient source evidence for its supplied answer has no defensible positive target under this design. [Exclusion review](checks/exclusions/REPORT.md) · [Development exclusions](checks/dev_exclusions/README.md) · [Per-question panels](audit/sets/)

## Complete coverage of saved runs

The main comparison covers 1,010 stored outputs. Additional outputs comprise 304 development states, 24 corrected pilot states, 24 failed-format pilot states and 36 one-step ablations. This makes **1,398 saved outputs**. I added 36 deterministic reconstructions of saved verification selections and 272 dated raw prefixes, for **1,706 states**. Every question in each history was searched at every state, with reuse of identical states. Scoring starts only when an entire source route has become eligible and each alternative is gated by its own last evidence session. All ending comparisons below use separate explicit passage readings. [All cuts, categories, percentages, intervals and counts](tables/review/aggregate.csv) · [Every historical state](tables/auto/session.csv)

Development includes two complete 19-session histories. B1s shortens the list. JS uses the joint pool and integer selection. The pilot is conv-41 through session 3 only. B2 adds a direct revision. The first pilot suffered a schema failure and is shown for completeness only. The shared-input ablations and verifier replays cover the third update of three development histories from the original JS prefixes. S2 prioritizes similarity, D2 anchor price, C2 group price. V0 audits all local candidates, V1 and V2 use two signature filters, V3 is the original selective check. These paired outputs do not form independent trajectories. Pilot prompts also differ from the final ones.
""")
for h,title in [('dev','Development endpoints'),('pilot','Corrected three-session pilot'),('failed','Failed-format endpoints'),('replay','One-step selection ablations'),('policies','Reconstructed verification choices')]:
    say('### '+title)
    active=sorted({a for x,a,u,c,k in agg if x==h})
    tb('Arm|n|Full|@1|@3|@5|@10|@20|256 tokens|1,000 tokens',[[a,agg[h,a,'positive','all','full']['n'],*[rate(agg[h,a,'positive','all',k]['rate']) for k in kcuts+['b256','b1000']]] for a in active])
say("""The patch also led the joint uncapped methods at five passages on the two development histories, where raw was stronger still. JS-F and JG-F had similar results there. No full, seven-history comparison of alternative price rules exists, so these small diagnostics cannot identify a universally preferable optimizer.

## Reproduction and evaluation cost

The constructor never received these references or questions. The retriever takes the original question unchanged and uses a single pinned all-MiniLM-L6-v2 CPU encoder with mean pooling, L2 normalization and exhaustive inner product. Query vectors use float32. Document vectors use float16 with float32 arithmetic at search. Stable ties use stored order. Every nonempty line is one passage unless it exceeds 96 Qwen tokens. Such lines split into successive nonoverlapping chunks near 64 tokens with sentence or word boundaries. Headers are never copied. The raw baseline uses date, speaker and normalized utterance text per line. Only the actual text of a passage is embedded. The same rule applies to every method.

The independent index test re-tokenized 189,270 endpoint payloads across the ten retrieval cuts, rechecked 101 packed indexes and checked all state strings. Main costs reflect live retrieval from saved endpoint indexes. The one-step replay latency values in the cost files combine question encoding and measured rank time, without a second online deployment replay. Query vectors, scores, annotations and duplicated archive files are research artifacts excluded from deployment.
""")
if final:
    offline=rows('offline')[-1];causal=rows('causal')[-1]
    log=Path('judge1.log').read_text().splitlines()
    wall=next(r.split()[1] for r in log if r.startswith('WALL '))
    say(f"""For efficiency, the original index run batched identical record texts across snapshots, with no cross-record attention. A second chronological build used only the preceding memory and new text. FP16 rounding can depend on batch composition. Out of {num(causal['queries'])} chronological searches, {num(causal['prefix_changed'])} changed the membership of at least one tested prefix. The largest observed endpoint component difference was {causal['max_abs_delta']}. This affected {causal['review_flipped']} reviewed status decisions and {causal['auto_flipped']} automated status decisions across all eleven cuts. [Causal replay check](tables/causal.csv) · [Changes](tables/causal_changed.json)

### Offline costs on the DGX Spark

- DistilRoBERTa processed **{num(offline['nli_pairs'])}** distinct within-history pairs, {num(offline['nli_tokens'])} unpadded tokens in {rate(offline['nli_s'])} seconds of measured scoring intervals. A superseded conv-49 screen added 319,718 pairs, 14,395,345 tokens and 32.27 seconds before the reference lock. Model startup and network transfers are separate.
- CPU audit embeddings and candidate nomination took {rate(offline['audit_sim_s'])} and {rate(offline['nominations_s'])} seconds respectively. The final pool contained {num(offline['singles'])} singles, {num(offline['pairs'])} pairs and {num(offline['triples'])} triples.
- The 8B verifier processed **{num(offline['prompts'])}** unique prompts once and emitted {num(offline['outputs'])} label tokens. It reported {num(offline['tokens'])} input tokens including {num(offline['prefix'])} reused through prefix caching. The classified groups occurred in {num(offline['state_applications'])} state and claim combinations before eligibility filtering. This counts opportunities to reuse decisions, without assuming a per-retrieval model call.
- Classification intervals totaled {rate(offline['classification_s'])} seconds. The logged process wall time was {wall} seconds including 206.2 seconds of startup. These elapsed times include scheduling effects. Codex reading effort was unmetered. There were no paid inference services. [Cost accounting](tables/offline.csv) · [Classifications](decisions/) · [Runtime log](judge1.log)

All comparisons are retrospective. The original text, reference definitions, thresholds, stored states, scores and observed failures are frozen in the archive. Citation and data terms follow Maharana et al., *Evaluating Very Long-Term Conversational Memory of LLM Agents*, ACL 2024, [LoCoMo data manifest](assets/data_manifest.json), [CC BY-NC 4.0](assets/LICENSE.txt).""")
Path('RESULTS.md').write_text('\n'.join(out))
print('Markdown bytes',Path('RESULTS.md').stat().st_size)
