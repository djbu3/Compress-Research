"""Answer-free line index for reviewers, to align identical passages across blinded states."""
import argparse,json,re
from pathlib import Path
from collections import defaultdict
def index(c):
    folder=Path('blind/eval/public',c)
    states=json.loads((folder/'states.json').read_text())
    lines=defaultdict(dict)
    for sid,row in states.items():
        for i,t in enumerate(row['memory'].splitlines(),1):
            lines[t][sid]=i
    return states,list(lines.items())
if __name__=='__main__':
    import sys
    states,rows=index(sys.argv[1])
    print([(i,x['n'],len(x['memory'].splitlines())) for i,x in states.items()])
    for j,(text,ids) in enumerate(rows,1):
        if len(sys.argv)>2 and not re.search(sys.argv[2],text,re.I):continue
        print(j,','.join(i[1:]+'='+str(n) for i,n in ids.items()),text)
