"""Locked comparison only, allocate larger answer allowance to every endpoint."""
import os,time,json
from pathlib import Path
import qa,qa_batch
from common import infer
from lock_eval import h
manifest=json.load(open('frozen_evaluation_manifest.json'))
assert all(h(p)==v for p,v in manifest['hashes'].items())
qa.MAX_TOKENS=qa_batch.MAX_TOKENS=manifest['answer_limit']
endpoints,skip=qa_batch.discover(Path('eval'),'eval')
assert not skip and len(endpoints)==35
with open('eval/qa_size_plan.jsonl','w') as out:
    from contextlib import redirect_stdout
    with redirect_stdout(out):qa_batch.dry(endpoints)
qa_batch.batch(Path('eval'),'eval',32,infer)
