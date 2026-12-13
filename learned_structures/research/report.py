"""Create printable tables only from the sealed artifacts. Unit = history unless indicated."""
import csv,statistics,json,gzip,collections,itertools
from pathlib import Path
def load(file):return json.load(gzip.open(file))
def rows(name):return list(csv.DictReader(open('tables/'+name+'.csv')))
def write(name,ds):
    with open('tables/'+name+'.csv','w') as f:
        w=csv.DictWriter(f,list(ds[0]));w.writeheader();w.writerows(ds)
def pf(x):return '—' if x is None or x=='' else f'{float(x)*100:.2f}'
def nv(x):return '—' if x is None or x=='' else f'{float(x):.2f}'
def ms(x):return '—' if x is None or x=='' else f'{float(x):.4f}'
def table(h,data):
    d=['| '+' | '.join(h)+' |','|---'+'|---:'*(len(h)-1)+'|']
    for r in data:
        assert len(r)==len(h),r
        d.append('| '+' | '.join(map(str,r))+' |')
    add('\n'.join(d))
mean=statistics.fmean
content=[]
def add(s):content.append(s)
def pri(r):return r['fit']=='17' and float(r['lr'])==.012
cases=dict(test='Familiar words',newlex='New shared words',renamed='Invented shared words',aliases='Unmatched aliases',filler='Invented + Foz.',newsyntax='New wording')
models='random length name bm25 dense hybrid ce linear cnn transformer hand near ptrClass ptrCopy ptrRandom ptrKeyRule ptrClosedMask ptrMask oracle'.split()
D={(r['method'],r['case']):r for r in rows('test') if pri(r)}
def simple(records,keys):
    return [[m]+[pf(d[k]) for k in keys.split()] for m,d in records]
add('''# Results on locked histories

Percentages unless labeled. Each view changes the same eight histories with 42 questions each. Each mirror score uses ten pairs per graph. The main fit was chosen before evaluation. The numerical companion includes [each history](tables/test_world.csv), [all aggregate fields](tables/test.csv), [paired intervals](tables/paired.csv), [development fits](tables/screens.csv) and [natural transfer](tables/natural.csv). Empty cells mean inapplicable or unrun. Labels are mapped in [Baselines](BASELINES.md).

## Ordered evidence selection

Exact means the emitted path matches every directed edge in order including date and modality, with termination. A raw ranker receives the correct cut length. The new wording column changes report and query syntax plus status language. The alias column supplies no dictionary.''')
table(['System',*cases.values()],[[m]+[pf(D.get((m,c),{}).get('exact')) for c in cases] for m in models])
for c in ['test','newlex','newsyntax']:
    group=[(m,D[m,c]) for m in models if (m,c) in D]
    add('## '+cases[c]+' · selection and containment')
    add('Full is availability of every necessary fact. Both is exact on both orders of a mirror. Tight means containment at union cost minus one on mirror questions, separately priced per representation. The last three columns use common token caps on all questions. Tight and Both columns have different denominators.')
    table(['System','Full','Exact','Both','Tight','Tight both','48','80','128'],simple(group,'full exact pair tight tightpair b48 b80 b128'))
    add('### '+cases[c]+' · components')
    add('Report is exact extraction per occurrence. Bind is both directed endpoints. Prec and Rec compare deduplicated states to the complete set of unique facts. Join uses the correct program and checks the first two edges on multi-hop paths. Plan is exact query parsing. Perfect reader and perfect state isolate different errors.')
    table(['System','Report','Bind','Prec','Rec','Join','Plan','Perfect reader','Perfect state'],simple(group[7:],'extract bind prec recall joined program query_only graph_only'))
    add('### '+cases[c]+' · paths and dates')
    table(['System','1 hop','2 hops','3 hops','Mirror','Status','Kin','Before','After'],simple(group,'hop1 hop2 hop3 mirror status family time_before time_after'))
add('''## Per-history cost on familiar language

Time in milliseconds. Write covers all six chunks, load covers state restore and lookup creation or raw indexing, and query is amortized over a batch. Weights and run-time structures are separate from zlib payload. Minimum and union are mean token costs on mirrored questions.''')
table(['System','Stored tokens','Bytes','Write','Load','Query','Minimum','Union'],[[m,nv(d['tokens']),nv(d['bytes']),ms(d['write_ms']),ms(d['load_ms']),ms(d['search_ms']),nv(d['low']),nv(d['union'])] for m in models for d in [D[m,'test']]])
add('## Intervention on the open key channel')
table(['ptrMask view','Full','Conflict-free','Report','Bind','Mode','Program','Exact','Both'],simple([(cases[c],D['ptrMask',c]) for c in cases],'full clean extract bind mode program exact pair'))
add('Gains in percentage points on new shared words for the primary copy model versus each comparison. Percentile intervals resample eight paired histories, 10,000 draws with seed 5309. Hub and tree columns separate the two synthetic topologies with four histories each. These intervals describe this generator and fit, with no multiplicity adjustment. The endpoint-only diagnostic removes relation identifiers while keeping the whole sequence, time and status.')
table(['Comparison','Metric','Gain','95% interval','Hub','Tree','Positive histories'],[[z['ref'],z['metric'],pf(z['diff']),'['+pf(z['lo'])+', '+pf(z['hi'])+']',pf(z['festival']),pf(z['campus']),z['positive']] for z in rows('paired') if z['case']=='newlex' and z['ref'] in ('ptrKeyRule','ptrRandom','near','ptrClosedMask','ptrCopy') and z['seed']=='17' and float(z['lr'])==.012 and z['metric'] in ('untyped','exact')])
F={(z['method'],z['case'],z['fit'],z['lr']):z for z in rows('test')}
add('### Fit sensitivity')
table(['Seed / rate','Familiar','Shared','Closed shared','Gain (pp)','Filler','Closed filler'],[[s+' / '+l,pf(get('test')),pf(get('newlex')),pf(get('newlex','ptrClosedMask')),pf(float(get('newlex'))-float(get('newlex','ptrClosedMask'))),pf(get('filler')),pf(get('filler','ptrClosedMask'))] for s,l in itertools.product(('17','53'),('0.012','0.006')) for get in [lambda c,m='ptrMask':F[m,c,s,l]['exact']]])
add('''## Intervention on the graph and language

Writer or reader wording alone uses the milder alternate template. Change is whether the first three returned edges changed under one April endpoint edit. Both worlds requires exact correctness before and after on affected mirror queries. The 29 affected questions are nested in eight graphs. World means receive equal weight. MPM is mentor → partner → mentor, excluded as an explicit training program. PMP is the reverse role pattern allowed during training. Both are probed in January in both wording orders, excluding revisits to the same edge.''')
probes=rows('probes')
table(['System','Ordinary','Writer shift','Reader shift','Change','Both worlds','MPM','PMP'],[[m]+[pf(mean(float(z[k]) for z in probes if z['key']==m and z[k])) for k in 'standard writer question changed both novel seen'.split()] for m in models if any(r['key']==m for r in probes)])
add('## Training interventions on separate replication histories')
add('Each cell is mean exact over six histories per view. A uses ordinary, alternate and implicit views. B adds invented role names. Compare rows within their block. Seeds change initialization, with training data held fixed.')
S={(r['model'],r['seed'],r['lr']):r for r in rows('screens') if r['group']=='search-rep' and r['case']=='mean'}
table(['Block and policy','17 / .012','17 / .006','53 / .012','53 / .006'],[[('B' if m.startswith('ptr') else 'A')+' · '+m]+[pf(S[m,s,l]['exact']) for s,l in itertools.product(('17','53'),('0.012','0.006'))] for m in 'cnn cfboth unpaired margin orient orientationcontrol shortest longest ptrClass ptrCopy ptrMask ptrRandom ptrKeyRule ptrClosedMask'.split()])
add('## Development variations without refitting')
add('Four histories per view. Each pair of columns is exact on all questions and exact on the matched mirror subset. Changes in the number or type of queries can affect overall means. The clean view removes distractors and implicit wording together.')
A={(r['method'],r['case']):r for r in rows('axes')}
M=['cnn','near','ptrClosedMask','ptrMask']
table(['Setting']+[m+' '+k for m in M for k in ('all','mirror')],[[c]+[pf(A[m,c][k]) for m in M for k in ('exact','mirror')] for c in dict.fromkeys(c for m,c in A)])
add('## Chronological acquisition and retention')
add('Cumulative recall of visible unique facts after each successive chunk. Retention of every correctly written tuple is guaranteed by append and duplicate suppression. Wrong tuples also persist. Only the first three chunks precede April. See [the per-session file](tables/sessions.csv) for new facts acquired immediately and missing facts recovered later. Set credit can include a correct tuple written for the wrong occurrence.')
steps=[]
for m,c in D:
    f=Path('results/final-test')/f'{m}_17_0.012_{c}.gz'
    if not f.exists():continue
    from cases import getworld,literal
    for i,r in enumerate(load(f)['rows']):
        _,w,keys=getworld(c,i)
        if m in ('near','ptrMask','ptrKeyRule','ptrRandom','ptrCopy'):w=literal(w,keys)
        emitted=iter(map(tuple,r['written']));old=set();seen=set()
        for n,g in enumerate(w[1]):
            new=set(g)-old;before=seen.copy();seen.update(next(emitted) for z in g)
            hist=old|new
            assert len(hist&seen)==r['steps'][n][1]
            steps.append(dict(method=m,case=c,seed=r['seed'],chunk=n+1,available=len(hist),correct=len(hist&seen),new=len(new),new_in_store=len(new&seen),prior_regained=len((old-before)&seen),prior_lost=len((old&before)-seen),recall=len(hist&seen)/len(hist)))
            old=hist
write('sessions',steps)
table(['System or case','Jan 1','Jan 2','Jan 3','Apr 1','Apr 2','Apr 3'],[[(m+' · '+c)]+[pf(mean(d['recall'] for d in steps if (d['method'],d['case'],d['chunk'])==(m,c,k))) for k in range(1,7)] for m,c in [('cnn','test'),('near','test'),('ptrMask','test'),('ptrClosedMask','newlex'),('ptrMask','newlex'),('ptrMask','filler'),('ptrMask','newsyntax')]])
add('## Local failure analysis')
add('This analysis follows the initial test. A relationship tag at punctuation adds a hop. The count below is over questions with the invented roles and prefix. The remaining columns use the controlled artificial inputs in the [local plan](research/LOCAL-PLAN.md). The sign of the largest non-background logit minus the background logit predicts whether that position is tagged. Moving the date three tokens away ensures it is outside the receptive field.')
data=[]
for a in rows('local'):
    if a['prefix']!='Xyz. In':continue
    s,l=a['seed'],a['lr'];b=next(b for b in rows('local') if b['prefix']=='Xyz. In the' and b['seed']==s and b['lr']==l)
    rs=load(f'results/final-test/ptrMask_{s}_{l}_filler.gz')['rows']
    k=[sum('.' in z['parsed'][1] for i,r in enumerate(rs) for z,q in zip(r['items'],getworld('filler',i)[1][2]) if q[3]==month) for month in (0,1)]
    data.append([s+' / '+l,*k,nv(a['jan']),nv(a['apr']),nv(b['jan']),nv(b['apr'])])
table(['Fit','Jan dots / 168','Apr dots / 168','Jan','Apr','Jan distant','Apr distant'],data)
add('## Development ledger')
add('Signed targets and observed differences are in percentage points. Warm seconds include fitting and evaluation or evaluation of a restored control. A met negative hypothesis can indicate a successful demonstration of failure. See [all hypotheses, references and next questions](LEDGER.csv).')
table(['ID','Policy','Reference','Endpoint','Goal','Observed','Outcome','Warm s'],[[z['id'],z['policy'],z['reference'],z['endpoint'],z['delta_pp'],nv(z['difference']),z['conclusion'],nv(z['warm_s'])] for z in rows('ledger')])
add('### C diagnostic panel')
add('Four development histories, fit 17 at .012. Each row uses one shared timing for all its probes. Baselines and key reuse are the main contrast. Writer, reader and edited graph hold other inputs fixed as in the final probe. Targets are specified in [Plan C](plans/C.md).')
ct=[]
for f in sorted(Path('results/contrast-dev').glob('*.gz')):
    a=load(f)
    ct.append(dict(model=a['key'],seed=17,rate=.012,warm=a['sec'],nonce=mean(r['scores']['exact'] for r in a['rows'] if r['case']=='nonce'),**{k:mean(r[k] for r in a['probes']) for k in ('standard','writer','question','both','novel','seen')}))
write('C',ct)
table(['Policy','Warm s','Invented','Familiar','Writer','Reader','Both worlds','MPM','PMP'],[[d['model'],nv(d['warm'])]+[pf(d[k]) for k in ('nonce','standard','writer','question','both','novel','seen')] for d in ct])
add('The template fell more than three points below the copy model on invented words. The local world edit and MPM tests were easy for multiple systems. A change in question phrasing was particularly damaging. This motivated the nuisance-word round. The [natural evaluation](research/NATURAL.md) is the separate external check.')
Path('RESULTS.md').write_text('\n\n'.join(content)+'\n')
