"""Extract the saved research archive into a fresh temporary directory, check all files and regenerate results."""
import tempfile,zipfile,os,subprocess,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
src=root.parent/'LoCoMo_Retrieval_20261213.zip'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='verify-locomo-') as d:
    dest=Path(d)/'locomo_retrieval'
    with zipfile.ZipFile(src) as z:z.extractall(d)
    subprocess.run(['sha256sum','-c','--quiet','artifact_hashes.txt'],cwd=dest,check=True)
    print('Extracted file hashes PASS',flush=True)
    before={p.relative_to(dest):digest(p) for p in (dest/'tables').rglob('*.csv')}
    before.update({p:digest(dest/p) for p in ['RESULTS.md','REPORT.html','EVIDENCE.html']})
    env=os.environ.copy()
    env.setdefault('RETRIEVAL_PYTHON',str(root.parent/'MEMORY_RESEARCH/.venv/bin/python'))
    subprocess.run(['bash','rebuild.sh'],cwd=dest,env=env,check=True)
    diffs=[str(p) for p in before if digest(dest/p)!=before[p]]
    assert not diffs,diffs
    print('Fresh offline rebuild PASS',len(before),'tables and reports matched')
