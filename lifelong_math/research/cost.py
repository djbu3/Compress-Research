from pathlib import Path
import csv
records=[]
for root in ['logs','synthetic/logs','transfer/logs','transfer/extra_order']:
    for f in sorted(Path(root).glob('cost.log' if 'extra' in root else '*.time')):
        for line in f.read_text().splitlines():
            if line.startswith('exit='):
                x=dict(v.split('=') for v in line.split() if '=' in v)
                records.append(dict(root=root,file=f.name,status=int(x['exit']),cpu_s=round(sum(float(x.get(k,0)) for k in ('user','sys','cpu_user','cpu_sys')),3),wall_s=float(x['wall']),peak_kib=max(int(x.get(k,0)) for k in ('peak_kib','maxrss_kib','rss_kib'))))
with open('tables/resources.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
print(len(records),sum(r['cpu_s'] for r in records),max(r['peak_kib'] for r in records))
