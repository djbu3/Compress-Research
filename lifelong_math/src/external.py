"""Projection with separate typed interfaces, no answer column read."""
import os,json,hashlib
from pathlib import Path
import pyarrow.parquet as pq
path=Path('resources/unopened.parquet')
assert hashlib.sha256(path.read_bytes()).hexdigest()==Path('resources/hotpot.sha256').read_text().split()[0]
for k in ['context','question','supporting_facts']:
    with Path('resources/'+k+'.jsonl').open('w') as f:
        for block in pq.ParquetFile(path).iter_batches(128,columns=[k],use_threads=False):
            for row in block.column(0).to_pylist():f.write(json.dumps(row,ensure_ascii=False)+'\n')
