from pathlib import Path
import csv, re
def rows(f):return list(csv.DictReader(open(f)))
def table(h,rr):return '\n|'+'|'.join(h)+'|\n|---|'+'---:|'*(len(h)-1)+'\n'+''.join('|'+'|'.join(str(x) for x in r)+'|\n' for r in rr)
def p(v):return f'{float(v)*100:.2f}'
def num(v):return f'{float(v):.3f}'
data=sorted(rows('tables/hidden.csv'),key=lambda r:-float(r['b80']))
def tab(h):
    return table(['System']+h.split(),[[r['method']]+[p(r[k]) for k in h.split()] for r in data])
def times():
    jobs=[]
    for scope in ['logs','neural/logs','packing/logs','transfer/logs']:
        for f in sorted(Path(scope).glob('*.time')):
            for i,line in enumerate(f.read_text().splitlines()):
                z=dict(re.findall(r'([a-zA-Z_]+)=([0-9.]+)',line))
                if not 'wall' in z:continue
                jobs.append(dict(area=scope,job=f.stem,run=i,seconds=z['wall'],cpu=float(z.get('user',z.get('cpu')))+float(z.get('sys',z.get('system'))),rss=z.get('peak_kib',z.get('peak_KiB',z.get('maxrss_KB'))),exit=z.get('exit',z.get('status'))))
    with open('tables/jobs.csv','w') as f:
        w=csv.DictWriter(f,jobs[0]);w.writeheader();w.writerows(jobs)
    for area in ['logs','neural/logs','packing/logs','transfer/logs']:
        v=[z for z in jobs if z['area']==area]
        yield [area,len(v),sum(float(z['seconds'])<=5 for z in v),round(sum(float(z['seconds']) for z in v),2),round(sum(z['cpu'] for z in v),2),max(int(z['rss']) for z in v)]
selected=rows('tables/paired.csv')
s='''# Complete results on the held-out histories

All values are measured. The [frozen comparison](FINAL-LOCK.md) used one pass over 24 histories, 960 questions. A second task used 160 matched pairs. The same 24 graphs appear in both tasks. Standard delivery is history-macro complete support in a prefix. Every category contributes ten questions per history. Dates and status must match. Storage has no cap. See [the archive guide](README.md) and [commands](COMMANDS.md).

## All synthetic systems

Percentages. **pres** counts unique propositions, **full** counts complete evidence sets in storage, **oracle** is the exact best feasible fraction at 80 with offline answer-support knowledge. The four category columns use 80 tokens. **frac** is the best fractional coverage of any sufficient path at 80. All retained results are in [the summary](tables/hidden.csv), [per-history means](tables/hidden_by_history.csv) and compressed per-question traces inside scores/hidden.
'''
s+=tab('pres full oracle b80 one multi time open frac')
s+='\n## Delivery across budgets\n\nPercentages for prefixes at four token cutoffs and five record cutoffs. Each system emits one order. The optimization baselines use an 80-token objective at all cutoffs.\n'
s+=tab('b48 b80 b128 b256 k1 k3 k5 k10 k20')
s+='\n## Cost\n\nMean serialized text tokens, compressed bytes including header, uncompressed UTF-8 bytes, milliseconds to maintain all 12 sessions and to reload and index one state, milliseconds per warm query, and mean tokens delivered at 80. Indexes are reconstructed. Timing excludes grading, generator, file I/O and training. All synthetic systems used zero external model calls. Neural global parameters and vocabularies are additional shared costs in [models.csv](neural/models.csv). Index memory is ephemeral. CPU time can vary with caches and scheduler.\n'
s+=table(['System','Tokens','Bytes','UTF-8','Write','Reload','Index','Query','Used'],[[r['method']]+[f'{float(r[k]):.1f}' for k in ['tokens','bytes','utf8']]+[num(r[k]) for k in ['write','load','index','search','spent']] for r in data])
s+='\n## Paired comparisons\n\nDifferences in points, two-sided 95% percentile intervals over 20,000 paired history resamples with seed 7611. Histories share a generator, model fit and vocabulary. Unadjusted intervals measure conditional variability. The last column applies the per-contrast gate at 80 only. A system claim also requires all prescribed comparisons and like-for-like information. [All metrics and family effects](tables/paired.csv) · [gained and lost items](tables/interventions.csv)\n'
s+=table(['Policy / control','Δ','Low','High','z','Festival','Campus','Gate'],[[r['policy']+' / '+r['reference']]+[f'{float(r[k]):.2f}' if r[k]!='constant' else 'constant' for k in ['difference_pp','lo_pp','hi_pp','z','festival','campus']]+[r['passes']] for r in selected if r['metric']=='b80'])
s+='\n## Stability of reference rankings\n\nSpearman correlations with average ranks for ties among 12 classical methods, including negative controls. The two-history gate also selected the classical settings. The 12-history replication repeats each question in two wordings. The 24-history final changes graph families **and** wording. These are shifts in data and sample size, with fixed session count. The comparison is descriptive. A dash indicates no variance. Query latency is noisy. [Source](tables/agreement.csv).\n'
s+=table(['Measure','Gate to replication','Gate to final','Replication to final'],[[a['metric']]+[num(z) if z else '—' for z in list(a.values())[1:]] for a in rows('tables/agreement.csv')])
s+='\n## Logged compute\n\nOne thread per process on a local Intel Core i7-7500U. [Individual time files](tables/jobs.csv) include debug, calibration, compound batches and validation. These are summed timed commands, excluding code writing, downloads, standalone summaries and later clean-copy checks. The denominator differs from the design ledger. RSS measures process high water. No new GPU inference or answer generation.\n'
s+=table(['Directory','Jobs','≤5 s','Wall s','CPU s','Max KiB'],list(times()))
s+='''\nIndividual jobs and the costs of prior model inference must be distinguished. [Transfer audit](transfer/RESULTS.md) covers actual text, [neural study](neural/README.md) covers model fitting, [codecs](packing/RESULTS.md) covers storage alternatives and [the mechanism](MECHANISM.md) covers order interventions. [121 development comparisons](LEDGER.csv) preserve negative findings.\n'''
Path('RESULTS.md').write_text(s)
