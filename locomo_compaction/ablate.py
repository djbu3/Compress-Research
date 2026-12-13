"""Dev only. Question-free replay of the same initial pool, matched live proposals."""
from chain import *
from construct import read
from optimize import solve
def replay(folder,c,k,arm):
    path=Path(folder)/c/'JS_B'
    out=Path('paired')/c/(arm+'_B')/f'{k:03}.json'
    if out.exists():return
    src=json.loads((path/f'{k:03}.json').read_text())
    if 'pool' not in src:
        print('unavailable',c,k,src['errors'],flush=True);return
    obj=read(src['calls'][0],[])
    prev=json.loads((path/f'{k-1:03}.json').read_text())['memory'] if k>1 else ''
    assert sha(prev)==src['previous_hash']
    session=json.loads(Path('inputs',c+'.json').read_text())[k-1]
    log=update(arm,'B',prev,session,backend((c,k,sha(prev),arm)),obj)
    assert all(log['pool'][i]['hash']==r['hash'] for i,r in src['pool'].items())
    log.update(conv=c,parent=str(path/f'{k:03}.json'),parent_prompt=src['calls'][0]['prompt_sha256'])
    if arm=='JG':
        log['identical_closed_pool']=solve(src['facts'],src['pool'],src['final']['edges'],1000,greedy=True)
    dump(out,log)
    print(c,k,arm,log['tokens'],log['errors'],flush=True)
if __name__=='__main__':
    folder=sys.argv[1];cs=sys.argv[2].split(',')
    t=time.time()
    with ThreadPoolExecutor(24) as ex:
        runs=[ex.submit(replay,folder,c,k,a) for c in cs for k in range(1,4) for a in ['JG','C2','S2','D2']]
        for j in runs:j.result()
    print('elapsed',time.time()-t)
