"""Offline diagnostic using the frozen development and synthetic tests."""
import csv,hashlib,json,time
from pathlib import Path
from signatures import check

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def compare(rows,arm,metric):
    truth=[x[metric] for x in rows]; decisions=[x[arm] for x in rows]
    nbad=sum(d and not t for d,t in zip(decisions,truth))
    nmiss=sum(t and not d for d,t in zip(decisions,truth))
    return dict(total=len(rows),accepted=sum(decisions),valid=sum(truth),
        bad_accepted=nbad,bad_total=len(rows)-sum(truth),valid_rejected=nmiss)
def run():
    source=Path('ledger/challenge.json')
    rows=[]; full=[]
    for item in json.loads(source.read_text()):
        start=time.perf_counter()
        result=check(item['facts'],item['text'])
        elapsed=time.perf_counter()-start
        row=dict(kind=item['type'],grounded=item['grounded'],all_entailed=all(item['entailed']),
                 safe=item['grounded'] and all(item['entailed']),flat=result['flat'],
                 structured=result['structured'],status=result['details']['status'],seconds=elapsed)
        rows.append(row)
        full.append(dict(**row,details=result['details']))
    with open('challenge.csv','w',newline='') as file:
        writer=csv.DictWriter(file,list(rows[0]));writer.writeheader();writer.writerows(rows)
    summaries={}
    for label,subset in [('development_transformations',rows[:-1]),('handoff_synthetic',rows[-1:])]:
        summaries[label]={metric:{arm:compare(subset,arm,metric) for arm in ('flat','structured')}
                          for metric in ['safe','all_entailed']}
    output=dict(source_sha256=sha(source),code_sha256=sha('signatures.py'),summaries=summaries,rows=full)
    Path('challenge_results.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(summaries,indent=2))
if __name__=='__main__': run()
