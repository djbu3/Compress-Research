import csv,statistics,sys
from pathlib import Path
import bench
here=Path('packing')
def main(stage):
    entries=[]
    for p in sorted((here/stage).glob('P*.gz')):
        x=bench.gz(p);s=x['summary'];tag=f"{stage}_{s['id']}"
        if stage!='smoke':
            out=(here/'logs'/(tag+'.time')).read_text().strip().splitlines()[-1].split()
            assert out[-1]=='status=0'
            s['wall_s']=float(out[0].split('=')[1])
        for method in ['ref','method']:
            for k in ['bytes','utf8','tokens','pres','full','b80','time','multi','oracle','update_ms','reload_ms','index_ms','search_ms']:
                if k in x[method][0]:s[method+'_'+k]=statistics.mean(a[k] for a in x[method])
        s['conclusion']='target met' if s['pass_screen'] else 'target missed'
        entries.append(s)
    assert entries
    with (here/f'{stage}.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(entries[0]));w.writeheader();w.writerows(entries)
    print('rows',len(entries),'total wall',sum(s.get('wall_s',0) for s in entries))
if __name__=='__main__':main(sys.argv[1])
