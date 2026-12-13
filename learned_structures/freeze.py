from pathlib import Path
import hashlib,json,subprocess,sys
def manifest():
    paths=[f for p in ['*.py','plans/*','models/*.pt','transfer/*.py','transfer/*.sha256','textbase/*.py','*.md'] for f in Path('.').glob(p)
       if f.name not in ['LOG.md','README.md','RESULTS.md','FINDING.md','MATH.md','REPRODUCE.md','BASELINES.md','EXPERIMENTS.md','PAPER-IDEA.md']]
    return {str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(paths)}
def verify():
    d=json.loads(Path('plans.lock').read_text())
    assert d['hashes']==manifest(),'protocol changed'
    return d['commit']
if __name__=='__main__':
    with open('plans.lock','x') as f:json.dump(dict(hashes=manifest(),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()),f,indent=1)
    print(verify())
