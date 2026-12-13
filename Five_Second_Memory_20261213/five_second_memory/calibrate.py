from bench import *
import controls
def main():
    stage,group=sys.argv[1:3]
    out=[]
    for name in group.split(','):
        for method in controls.grid[name]:
            for variant in ('plain','paraphrase'):
                path=f'scores/grid/{stage}_{variant}_{method}.gz'
                r=run(block(stage),'atomic',method,variant,engine=controls.evaluate)
                writegz(path,r)
                out.append(dict(method=method,family=name,variant=variant,score=r['mean']['b80']))
    dump('scores/grid/'+stage+'_'+group+'.json',out)
def select():
    res={}
    for g in controls.grid:
        v={k:np.mean([gz(f'scores/grid/gate_{var}_{k}.gz')['mean']['b80'] for var in ('plain','paraphrase')]) for k in controls.grid[g]}
        res[g]=max(v,key=v.get);print(g,res[g],v[res[g]])
    dump('data/calibration.json',res)
if __name__=='__main__':
    if sys.argv[1]=='select':select()
    else:main()
