from pathlib import Path
import json,hashlib
base=Path('../locomo_compaction');wanted={s[66:]:s[:64] for s in (base/'artifact_hashes.txt').read_text().splitlines()}
for p in (base/'inputs').glob('conv-*.json'):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==wanted['inputs/'+p.name]
    a=json.loads(p.read_text())
    if p.stem=='conv-41':a=a[:3]
    for s in a:
        assert set(s)=={'date','session','turns'}
        for t in s['turns']:assert set(t)=={'speaker','text','dia_id'}
    Path('sources').mkdir(exist_ok=True)
    Path('sources',p.name).write_text(json.dumps(a,ensure_ascii=False))
