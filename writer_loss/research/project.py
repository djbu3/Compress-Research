"""Self-contained restricted subset of the prior experiment."""
from pathlib import Path
import os,hashlib,shutil
base=Path(os.environ.get('LIFELONG_MATH',Path.home()/'lifelong_math'))
out=Path('prior')
files=set()
for pattern in ['tables/lifetime.csv','screens/support_private.gz','inputs/src/*.py','inputs/frozen/assets/*','inputs/frozen/review_protocol.md','inputs/tables/report/maintenance.csv']:
    files.update(base.glob(pattern))
for h in ['26','30','42','43','44','47','48','49','50']:
    for spec in ['chron/{h}/*_all.json','snap/{h}/*_all.json','snap/{h}/raw.json','sources/conv-{h}.json','writers2/*/conv-{h}/*.json','review/{h}/*_all.json','frozen/audit/sets/conv-{h}.json','frozen/scores/review/conv-{h}.jsonl.gz','frozen/queries/conv-{h}.json','emb/*/{h}/e5.*','emb/*/{h}/ext.*']:
        files.update((base/'inputs').glob(spec.format(h=h)))
lines=[];sz=0
for p in sorted(files):
    if not p.is_file():continue
    dest=out/p.relative_to(base);dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(p,dest)
    assert p.read_bytes()==dest.read_bytes()
    sz+=dest.stat().st_size
    lines.append(hashlib.sha256(dest.read_bytes()).hexdigest()+'  '+str(dest))
Path('research/prior.sha256').write_text('\n'.join(lines)+'\n')
print(len(files),sz)
