"""Freeze deployment variants and resource estimate after the development ablations."""
from pathlib import Path
import time,sys,json,hashlib
from common import count,dump
from construct import allowed
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(candidate,simple):
    dst=Path('frozen_evaluation_manifest.json')
    if dst.exists():raise FileExistsError(dst)
    assert candidate in ['JS','JG'] and simple in ['B1','B1s','B1p']
    split=json.loads(Path('split_manifest.json').read_text())
    panel=[('B','B1'),('B',simple),('B',candidate),('F','B1'),('F',candidate)]
    projections=[]
    for track,arm in panel:
        folder=Path('prose' if arm=='B1p' else 'short' if arm=='B1s' else 'dev')
        logs=[json.loads(p.read_text()) for p in folder.glob(f'conv-*/{arm}_{track}/*.json')]
        assert len(logs)==38
        for c in split['eval']:
            sessions=json.loads(Path('inputs',c+'.json').read_text())
            n=len(sessions); ratio=n/len(logs)
            projections.append(dict(conv=c,arm=arm,track=track,sessions=n,observed_source_tokens=sum(count(allowed('',s)) for s in sessions),
                                    projected_input=round(sum(r['in_tokens'] for l in logs for r in l['calls'])*ratio),
                                    projected_output=round(sum(r['out_tokens'] for l in logs for r in l['calls'])*ratio),
                                    projected_calls=round(sum(len(l['calls']) for l in logs)*ratio)))
    files=['construct.py','grammar.py','optimize.py','common.py','prompts.py','signatures.py','chain.py','qa.py','qa_batch.py','qa_summary.py','scorer.py','blind.py','facts_report.py','dev_manifest.md','selection.md','model_manifest.json','data_manifest.json','split_manifest.json','exposure_manifest.json','prompt_manifest.json','resolved_config.yaml','ledger/freeze.json','tokenizer.json','launch.sh','run_eval.py','endpoint_qa.py']
    files+=[str(p) for p in Path('inputs').glob('*.json')]+[str(p) for p in Path('ledger').glob('conv-*.json')]
    report=dict(panel=panel,split=split,hashes={p:h(p) for p in files},locked=time.time(),margins_pp=dict(qa=2,retention=5,unsupported=5),
        projections_from_development=projections,unique_final_histories=7,qa_requests=1489*5,answer_limit=192,qa_max_output_tokens=1489*5*192,
        comparison='conversation macro primary. Server prefix caching enabled, single paired seed. End-to-end wall time under continuous batching. Logical per-arm token charges include shared requests.',
        caveat='Projected per-update usage extrapolates from 19 sessions. Longer F histories may cost more. The exact state limit is 1000 on B only. No paid model service.')
    dump(dst,report)
    for k in ('sessions','projected_calls','projected_input','projected_output'):print(k,sum(d[k] for d in projections))
if __name__=='__main__':main(*sys.argv[1:])
