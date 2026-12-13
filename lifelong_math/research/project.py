"""Copy exactly the predecessor files used for the private cached replay."""
from pathlib import Path
import csv,os,shutil,hashlib
source=Path(os.environ.get('DISCOVERY',str(Path.home()/'locomo_discovery')))
dest=Path('inputs');files=set()
for pat in ('src/*.py','sources/*.json','frozen/audit/sets/*.json','frozen/scores/review/*.gz','frozen/queries/*.json','frozen/assets/*','frozen/review_protocol.md','review/*/*.json','snap/*/*.json','writers2/*/*/*.json','deployment/*/switch.z','jobs/dev/*.json','jobs/test/*.json','tables/report/systems.csv','tables/report/maintenance.csv','tables/report/live.csv','tables/codec_test.csv','assets/*.sha256','research/POOLS.md','research/pools*.csv','model_download.sh','mini_download.sh','frozen/states/*.json'):
    files.update(source.glob(pat))
for rank in ('mini','e5','ext'):
    for mode in ('dev','test'):
        for fmt in ('json','npz'):files.update(source.glob(f'emb/{mode}/*/{rank}.{fmt}'))
for p in source.glob('chron/*/*.json'):
    if 'all' in p.name or p.parent.name in ('26','30') or 'density' in p.name or 'diverse' in p.name:files.add(p)
index={(r['arm'],r['rank']):r['folder'] for r in csv.DictReader(open(source/'tables/report/systems.csv'))}
for r in list(csv.DictReader(open('tables/prior.csv')))+[dict(arm=a,rank=m) for (a,m) in index if m in ('single96','e5_joint') and a in ('B1_F','JG_F','raw_all','atom_all','event_all')]:
    a=r['arm'];m=r['rank']
    files.update(source.glob(f'tables/{index[a,m]}/audit/*/{a}/{m}.jsonl.gz'))
manifest={p:r for r,p in (x.rstrip().split('  ',1) for x in (source/'archive.sha256').read_text().splitlines())}
out=[]
for f in sorted(files):
    if not f.is_file():continue
    k=str(f.relative_to(source))
    h=hashlib.sha256(f.read_bytes()).hexdigest()
    assert manifest.get(k)==h,k
    t=dest/k;t.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,t)
    out.append(h+'  '+str(t))
Path('provenance/inputs.sha256').write_text('\n'.join(out)+'\n')
print(len(out),'verified files copied')
