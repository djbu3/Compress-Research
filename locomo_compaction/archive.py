"""Build a portable local artifact, retaining every input and measured trace."""
from pathlib import Path
import hashlib,zipfile,sys
root=Path('.')
out=Path('../LoCoMo_Compaction_20261213.zip')
def include(p):
    return p.is_file() and not any(k in p.parts for k in ('.venv','.git','__pycache__')) and p.name not in ('qwen35.json','artifact_hashes.txt') and p.suffix not in ['.pyc','.tmp','.zip']
def missing_links():
    for k in ['devjoint','devdirect']:
        for p in Path(k).glob('conv-*/*_*'):
            assert p.is_symlink() and p.is_dir()
            yield str(p),str(p.readlink())
if __name__=='__main__':
    import json
    link_map=Path('review_view_links.json')
    links=dict(missing_links())
    if links or not link_map.exists():link_map.write_text(json.dumps(links,indent=2))
    files=sorted(f for f in root.rglob('*') if include(f))
    m=Path('artifact_hashes.txt');m.write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in files))
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files+[m]:
            z.write(p,'locomo_compaction/'+p.as_posix())
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        print(len(z.infolist()),'files',out.stat().st_size,'bytes',hashlib.sha256(out.read_bytes()).hexdigest())
