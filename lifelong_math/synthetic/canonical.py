"""Match the original NumPy scalar summation of outcomes after Python JSON replay."""
from pathlib import Path
import csv
import numpy as np
def read(p):
    with Path(p).open() as f:return list(csv.DictReader(f))
src=read('results/gate_decisions.csv')
path=Path('results/gate_summary.csv')
data=read(path)
maximum=0.
for row in data:
    b=int(row['B']);t=float(row['t'])
    trials=[d for d in src if (b==0 or int(d['B'])==b) and (t==0 or float(d['t'])==t) and d['method']==row['method']]
    assert len(trials)==int(row['cases'])
    for output,key in [('utility','future'),('all','actual_all'),('exact','exact_future')]:
        mean=sum(np.float64(d[key]) for d in trials)/len(trials)
        maximum=max(maximum,abs(float(row[output])-mean))
        row[output]=str(mean)
assert maximum<1e-12
with path.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
print('largest absolute difference before NumPy scalar canonicalization',maximum)
