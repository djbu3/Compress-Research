from pathlib import Path
from time import sleep
import subprocess
sets={'devjoint':[('dev',a+'_'+t) for a in ['JS','JG'] for t in ['B','F']],
      'devdirect':[('dev','B1_B'),('dev','B1_F'),('short','B1s_B'),('prose','B1p_B')]}
for name,dirs in sets.items():
    while not all(Path(folder,c,d,'019.json').exists() for folder,d in dirs for c in ['conv-26','conv-30']):sleep(10)
    for c in ['conv-26','conv-30']:
        base=Path(name,c)
        base.mkdir(exist_ok=True,parents=True)
        for folder,d in dirs:
            if not (base/d).exists():(base/d).symlink_to(Path('../..',folder,c,d))
    subprocess.run(['python3','blind.py','make',name,'dev','--convs','conv-26,conv-30'],check=True)
