from chain import *
from lock_eval import h
manifest=json.load(open('frozen_evaluation_manifest.json'))
assert all(h(p)==v for p,v in manifest["hashes"].items() if not p.startswith(("ledger/", "qa", "blind", "scorer", "fact")))
start=time.time()
# One serial worker for each history and trajectory. No evaluation labels here.
with ThreadPoolExecutor(35) as ex:
    fs=[ex.submit(chain,'eval',c,arm,t) for c in manifest['split']['eval'] for t,arm in manifest['panel']]
    for f in fs:f.result()
info=dict(start=start,seconds=time.time()-start,argv=sys.argv,unique_calls=len(jobs))
with open('wall.jsonl','a') as f:f.write(json.dumps(info)+'\n')
print(info)
