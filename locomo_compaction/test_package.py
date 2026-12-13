"""Check ZIP bytes, offline reporting and all frozen results after a clean extraction."""
import hashlib,sys,tempfile,zipfile,subprocess
from pathlib import Path
bundle=Path('../LoCoMo_Compaction_20261213.zip')
with tempfile.TemporaryDirectory(prefix='locomo-package-check-') as tmp:
    with zipfile.ZipFile(bundle) as archive:
        assert archive.testzip() is None
        assert all(n.startswith('locomo_compaction/') and '..' not in Path(n).parts for n in archive.namelist())
        assert len(set(n.casefold() for n in archive.namelist()))==len(archive.infolist())
        archive.extractall(tmp)
    cwd=Path(tmp)/'locomo_compaction'
    def sha(p):return hashlib.sha256((cwd/p).read_bytes()).hexdigest()
    for row in (cwd/'artifact_hashes.txt').read_text().splitlines():
        digest,path=row.split('  ',1)
        assert sha(path)==digest,path
    print('All file hashes correct in extracted ZIP')
    for command in (['verify_artifacts.py'],['tables.py','eval'],['tables.py','dev']):
        subprocess.run([sys.executable,'-B',*command],check=True,cwd=cwd)
    for name in ['eval/TABLES.md','dev/TABLES.md','eval/all_metrics.csv','eval/paired_metrics.csv']:
        assert sha(name)==hashlib.sha256(Path(name).read_bytes()).hexdigest(),name
    for page in ['START_HERE.html','EXPLORER.html','README.md','RESULTS.md']:
        assert (cwd/page).is_file()
    print('PASS clean extraction and offline table reproduction',hashlib.sha256(bundle.read_bytes()).hexdigest())
