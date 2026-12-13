"""Print measured primary endpoint values from the paired script."""
import csv
from endpoints import out,arms
def read(name):
    with (out/name).open() as fp:return list(csv.DictReader(fp))
rows={(r['method'],r['budget'],r['targets']):r for r in read('summary.csv')}
delta=read('paired.csv')
def pct(x):return f"{float(x)*100:.2f}"
for p in ('t256','k5','t1000'):
    print('##',p)
    for m in arms:
        row=[m]
        for z in ('all','one','multi'):
            r=rows[m,p,z]
            row.append(' / '.join([pct(r['all']),pct(r['marked_all']),f"{float(r['distinct']):.3f}"]))
        row.extend([f"{float(rows[m,p,'all'][k]):.2f}" for k in ('n','tokens')])
        print('| '+' | '.join(row)+' |')
for r in delta:
    if r['targets']=='all' and r['metric']!='distinct':
        print(r['method'],r['metric'],pct(r['delta']),pct(r['lower']),pct(r['upper']),r['wins'],r['losses'])
