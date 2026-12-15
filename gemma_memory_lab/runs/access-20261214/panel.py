"""Private offline annotation audit. No model input."""
import hashlib, json, os
from pathlib import Path
from gemma_memory_lab.diagnostics import labels

def blind(qid):
    return hashlib.sha256(('marked-source-audit-v1/' + qid).encode()).hexdigest()
def panel(path):
    rows = json.load(open(path))["rows"]
    by_outcome = {}
    for r in rows:
        if r['status'] != 'eligible':
            continue
        key = tuple(r['hits'][k] == r['required'] for k in ('linked', 'same_size'))
        by_outcome.setdefault(key, []).append(r['qid'])
    return sorted([(qid, outcome) for outcome, ids in by_outcome.items()
                   for qid in sorted(ids, key=blind)[:4]], key=lambda pair: blind(pair[0]))

if __name__ == "__main__":
    data = json.load(open(os.environ['LO']))
    samples = panel(Path(os.environ["RUN"])/'locomo-links.json')
    annotated = labels("locomo",data,[])
    for idx, (qid, _) in enumerate(samples):
        key, qi = qid.split(':')
        conv = next(h for h in data if h['sample_id']==key)
        c = conv["conversation"]
        qa = conv["qa"][int(qi)]
        print(idx+1,qa['question'],' / ',qa['answer'])
        for _, ref in sorted(annotated[qid]):
            s='session_'+ref.split(':')[0][1:]
            t=next(t for t in c[s] if t['dia_id']==ref)
            print(c[s+'_date_time'],t['speaker'],t.get("text"),t.get("blip_caption",""))
