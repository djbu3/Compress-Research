"""Publish measured metrics without hand transcribing the full budget grid."""
from projection import ROOT
from retriever import CONTROLS,CAPS,K,POLICIES
import csv

out=ROOT/'TABLES.md'
lines=[]
emit=lines.append
def read(name,split='test'):
    with (ROOT/'runs'/split/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def index(name,cols,split='test'):
    return {tuple(r[k] for k in cols.split()):r for r in read(name,split)}
def pct(x):return f'{float(x)*100:.1f}'
def num(x):return f'{float(x):.1f}'
def ms(x):return f'{float(x)*1000:.2f}'
def row(seq):emit('| '+' | '.join(map(str,seq))+' |')
def table(*col):
    emit('')
    row(col)
    row(['---']*len(col))
def title(s):emit('\n## '+s)
def sub(s):emit('\n### '+s)
def delta(r):return ' '.join([pct(r['delta']),'['+pct(r['lower'])+', '+pct(r['upper'])+']'])
def count(r):return f"{r['wins']} / {r['losses']}"

emit('# LongMemEval-S measured retrieval tables')
emit('\nAll rates are percentages. Deltas are percentage points. Differences and 95% percentile intervals use paired questions. The test panel has 459 non-abstention questions. Resource measurements include all 488 held-out queries. See [protocol](PROTOCOL.md) and [report](REPORT.md).')
sm=index('summary','policy method budget')
paired=index('paired','policy method budget metric')
sec=index('secondary_pairs','policy method base_policy base_method budget metric')
age=index('age','policy method budget lag')
st=index('strata','policy method budget kind level')
cost=index('costs','policy method')
dev=index('summary','policy method budget','dev_frozen')
title('Pilot, 11 eligible questions')
table('Policy','Method','Session All at 256','Partial','Marked All','Empty','Mean tokens')
for policy in POLICIES:
    for m in CONTROLS:
        r=dev[policy,m,'t256']
        row([policy,m,*[pct(r[z]) for z in ('all','partial','marked_all','empty')],num(r['tokens'])])
points=[f'k{k}' for k in K]+[f't{t}' for t in CAPS]
for p in POLICIES:
    title('Whole messages' if p=='turn' else 'At most 96 body tokens per chunk')
    for dim,label in [('all','Session All'),('partial','Partial'),('marked_all','Marked All'),('empty','Empty'),('tokens','Mean serialized Qwen tokens')]:
        sub(label)
        table('Method',*points)
        for m in CONTROLS:
            row([m,*[(num if dim=='tokens' else pct)(sm[p,m,b][dim]) for b in points]])
    sub('Paired differences from BM25')
    table('Metric','Method','k5','256','256 wins / losses','1000')
    for dim in ('all','partial','marked_all'):
        for m in CONTROLS:
            if m=='BM25':continue
            a,b,c=[paired[p,m,j,dim] for j in ('k5','t256','t1000')]
            row([dim,m,delta(a),delta(b),count(b),delta(c)])
    sub('Per-target recall by number of later listed sessions')
    bins=['0-9','10-24','25+']
    table('Budget','Method',*[x+' (n='+age[p,'BM25','t256',x]['targets']+')' for x in bins])
    for b in ('k5','t256','t1000'):
        for m in CONTROLS:
            row([b,m,*[pct(age[p,m,b,x]['recall']) for x in bins]])
    sub('Session All at 256 by question stratum')
    table('Stratum','Level','Queries',*CONTROLS)
    for x,m,b,kind,lvl in st:
        if p==x and m=='BM25' and b=='t256':
            r=st[x,m,b,kind,lvl]
            row([kind,lvl,r['queries'],*[pct(st[p,z,'t256',kind,lvl]['all']) for z in CONTROLS]])
    sub('Resource costs per query in milliseconds')
    emit('\nLoad is the source row projection. Make includes splitting where applicable. The method-specific index time applies on a cold build. Serialization times cover all nine prefix diagnostics and multiple tokenizer passes.')
    table('Method','Load','Make','Index','Rank','Rank p95','Serialize','Serialize p95','Records','UTF-8 bytes')
    for m in CONTROLS:
        r=cost[p,m]
        row([m,*[ms(r[k]) for k in ('load_s_mean','make_s_mean','index_s_mean','rank_s_mean','rank_s_p95','serialize_s_mean','serialize_s_p95')],num(r['records_mean']),num(r['bytes_mean'])])
title('Supplementary paired differences')
emit('\nEach row subtracts the reference on the same 459 questions. These descriptive intervals are unadjusted for the number of contrasts.')
for dim in ('all','marked_all'):
    sub(dim.replace('_',' ').title())
    table('Policy and method','Reference','k5','256','256 wins / losses','1000')
    for (p1,m1,p2,m2,b,d) in sec:
        if dim!=d or b!='t256':continue
        a,b,c=[sec[p1,m1,p2,m2,j,dim] for j in ('k5','t256','t1000')]
        row([p1+' '+m1,p2+' '+m2,delta(a),delta(b),count(b),delta(c)])
out.write_text('\n'.join(lines)+'\n')
print(out,len(lines),'lines')
