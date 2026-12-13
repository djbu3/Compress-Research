"""Emit complete numerical tables from cached judgments, requiring no neural model."""
from bounds import *
from rank import B,K
from pathlib import Path
def tab(header,rows):
    return '\n'.join('| '+' | '.join(map(str,r))+' |' for r in [header,['---']*len(header),*rows])
def pct(v):return f'{float(v)*100:.2f}'
def num(v):return f'{float(v):,.1f}'
def write():
    out=[];p=out.append
    p('# LongMemEval-S transfer tables')
    p('All rates are percentages over 420 eligible histories averaged over seeds within history. Each history has one original benchmark query. The cost table covers every attempted history in the retrospective split, including abstentions and unobservable future targets. Exact and empirical probabilities have different sampling variation. All marks and session hits are position proxies.')
    p('## Full storage, exact probabilities')
    p('Random sizes permutes the positions while retaining the session sizes. Exact disjunction refers to hitting at least one message in each target session. The global permutation is an offline control.')
    ex=csv_rows('exact_summary')
    p(tab(['Rate','Population','N','Message','Shared','Random sizes','Pair','Shuffled pair','Any per session, individual','Any per session, shared'],
          [[r['p'],r['pop']+' '+r['stratum'],r['n'],*[pct(r[k]) for k in 'independent session random_global pairs shuffled or_indep or_session'.split()]]
           for r in ex if r['split']=='test' and (r['stratum']=='all' or r['p']=='0.5')]))
    p('## Measured costs')
    p('The rank column is mean warm time in milliseconds after per-message term extraction, with posting and corpus statistics recomputed for selected records. It excludes query preprocessing, index opening and payload rendering. The direct replay below includes real text. The FIFO suffix gives the hard cap in tokens.')
    b=csv_rows('test_budget')
    p(tab(['Order','Rate','Mean records','Stored tokens','Bytes','Rank ms','Mean delivered at 256'],
        [[r['arm'],r['p'] if float(r['p'])<1 else '—',num(r['n']),num(r['tokens']),num(r['bytes']),f"{float(r['rank_ms']):.3f}",num(r['t256'])] for r in b]))
    for key,desc in [('marked','All marked messages'),('sessions','Any message per target session'),('partial','Fraction of marked messages')]:
        p('## '+desc+', initial eight replications')
        cuts=['full','k1','k3','k5','k10','k20','t128','t256','t512','t1000']
        p(tab(['Order','Rate']+cuts,[[a,q if float(q)<1 else '—',*[pct(next(v[key] for v in g if v['cut']==c)) for c in cuts]] for (a,q),g in group(csv_rows('test_summary'),'arm p')]))
    p('## Fixed caps, historical survival')
    p('First means support after the update when all marks became eligible. Lost means that initial complete set was subsequently evicted. The maximum is the largest observed update. Admissions within an individual session are evaluated together at its end.')
    src=csv_rows('test_timeline');tops={}
    for path in Path('runs/ranked').glob('*.json'):
        if int(path.stem)<12:continue
        x=load(path)
        for k,records in x['caps'].items():tops[k]=max(tops.get(k,0),max(int(t[0]) for t in records))
    p(tab(['Order','First','Lost','Final','Peak tokens'],[[r['arm'],pct(r['acquired']),pct(r['lost']),pct(r['held']),tops[r['arm']]] for r in src if r['arm'] in tops]))
    p('## Precision check at rate 0.5')
    z=csv_rows('replicated_summary')
    p('Each of 64 fresh random tapes has a complement. The two masks together imply exact marginal coverage of one-half and equal average cost. Bootstraps operate over paired histories. The last column is Monte Carlo standard error (percentage points) of the average change across 64 independent draw pairs, conditional on the data.')
    p(tab(['Metric','Cut','Stratum','N','Independent','Shared','Delta','Low','High','SE'],[[r['metric'],r['cut'],r['stratum'],r['n'],*[pct(r[k]) for k in 'independent session delta lo hi seed_SE'.split()]] for r in z if r['stratum']=='all' or (r['metric']=='marked' and r['cut'] in ('full','t256','k5'))]))
    p('## One-mark histories, conditional on retention')
    p('Counts for five diagnostics and rates for the last two rows. In each history and arm exactly half the samples include the unique marked message. The differences in counts of outranking messages describe how retained evidence faces competition.')
    p(tab(['Metric','N','Independent','Shared','Delta','Low','High'],[[r['metric'],r['n'],*[(pct(r[k]) if r['metric'] in ['t256','k5'] else f"{float(r[k]):.3f}") for k in 'independent session delta lo hi'.split()]] for r in csv_rows('replicated_crowding')]))
    p('## Independent direct replay')
    z=csv_rows('live')
    stats=[]
    for (a,),g in group(z,'arm'):
        rg=lambda t:np.asarray([float(r[t]) for r in g])
        stats.append(dict(arm=a,histories=len(g),updates=rg('sessions').sum(),writer_ms_update=rg('updates_ms').sum()/rg('sessions').sum(),open_ms=np.median(rg('open_ms')),query_median_ms=np.median(rg('fresh_query_ms')),query_p95_ms=np.percentile(rg('fresh_query_ms'),95)))
    save('live_summary',stats)
    p('All values are milliseconds. Writer is per arrival and covers a session. Open includes decoding and building the transient BM25 index. Query starts from the loaded index and original question and includes rendering the budgeted result. The FIFO reference writer deliberately decodes and recounts from the payload to avoid persistent bookkeeping. It is a slow correctness check.')
    p(tab(['Arm','Histories','Updates','Writer/update','Open median','Query median','Query p95'],[[r['arm'],r['histories'],int(r['updates']),*[f"{r[k]:.3f}" for k in 'writer_ms_update open_ms query_median_ms query_p95_ms'.split()]] for r in stats]))
    Path('TABLES.md').write_text('\n\n'.join(out)+'\n')
if __name__=='__main__':write()
