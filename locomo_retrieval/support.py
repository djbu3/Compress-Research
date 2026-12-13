from pathlib import Path
import hashlib,json,csv,time
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def emit(p,v):
    p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False));tmp.replace(p)
def table(p,rows):
    rows=list(rows);p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def timer():return time.perf_counter_ns()
