"""Check an archived run offline, without reissuing any inference calls."""
from pathlib import Path
import json,hashlib,csv,sys
from validate import validate
from qa_summary import read_verified
from qa_batch import discover
from lock_eval import h
from blind import expand
def verify():
    m=json.load(open('frozen_evaluation_manifest.json'))
    assert all(h(p)==v for p,v in m['hashes'].items())
    for f in ('pilot','dev','prose','short','eval'):
        validate(f)
    endpoints,excluded=discover(Path('eval'),'eval')
    assert not excluded and len(endpoints)==len(m['panel'])*7==35
    assert sum(len(read_verified(Path('eval'),ep)) for ep in endpoints)==m['qa_requests']
    paths=sorted(Path('eval').glob('conv-*/*_*/*.json'));assert len(paths)==1010
    assert all(json.load(open(p))['tokens']<=1000 for p in paths if p.parent.name.endswith('_B'))
    for cohort in ('pilot','devjoint','devdirect','eval'):
        folder=Path('blind')/cohort;key=json.load(open(folder/'private/key.json'))
        fs=[];cs=[]
        for c,d in key['conversations'].items():
            a,b=expand(folder,c,d);fs.extend(a);cs.extend(b)
        for stem,expected in [('fact_audit',fs),('claim_audit',cs)]:
            src=list(csv.DictReader(open(folder/(stem+'.csv'))))
            assert src==[{k:str(v) for k,v in r.items()} for r in expected],(stem,cohort)
        print(cohort,len(fs),'target and',len(cs),'claim judgments expanded')
    print('PASS frozen hashes, trajectories, counts, QA and blind label expansion')
if __name__=='__main__':verify()
