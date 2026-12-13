"""Generate answer-free offsets for retrieval and a scorer-only label file."""
from collections import Counter
import json
from pathlib import Path
from projection import SOURCE, SOURCE_SHA, ROOT, verify, sha, binary_json, project, put, writejson

P = ROOT / 'projection'
OFF = ROOT / 'offline'


def prepare():
    verify(SOURCE,SOURCE_SHA)
    P.mkdir(exist_ok=True)
    OFF.mkdir(exist_ok=True)
    totals = Counter()
    counts = Counter()
    index = []
    for start,size,row in binary_json(SOURCE):
        key = row['question_id']
        ids = row['haystack_session_ids']
        sessions = row['haystack_sessions']
        gold = set(row['answer_session_ids'])
        dates = row['haystack_dates']
        assert len(ids)==len(sessions)==len(dates)
        history,question = project(row)
        assert question and all(isinstance(t,str) for _,s in history for _,t in s)
        # Extra bookkeeping is detached before any retriever receives a history.
        marks = [[i,j] for i,s in enumerate(sessions) for j,t in enumerate(s) if t.get('has_answer') is True]
        targets = [i for i,x in enumerate(ids) if x in gold]
        abstain = key.endswith('_abs')
        meta = dict(id=key, category=row['question_type'], abstain=abstain,
                    targets=targets, marked=marks, question_date=row['question_date'],
                    sessions=len(ids), messages=sum(map(len,sessions)),
                    target_dates=[dates[i] for i in targets], missing=len(gold-set(ids)))
        index.append((sha('17|'+key),dict(start=start,size=size),meta))
        counts.update(r for _,s in history for r,_ in s)
        totals.update(rows=1, messages=meta['messages'], sessions=len(ids), abstain=int(abstain),
                      duplicate_sid_rows=int(len(set(ids))!=len(ids)),
                      no_target_nonabstain=int(not abstain and not targets),
                      missing_target_nonabstain=int(not abstain and bool(gold-set(ids))),
                      no_marked_nonabstain=int(not abstain and not marks),
                      mark_session_mismatch=int(not abstain and {p for p,_ in marks}!=set(targets)),
                      dates_unsorted=int(sorted(dates)!=dates), empty_sessions=sum(not s for s in sessions))
    assert len({h for h,_,_ in index}) == len(index) == 500
    index.sort()
    split_stats={}
    for split,items,start in [('dev',index[:12],0),('test',index[12:],12)]:
        names=[]
        with (P/f'{split}.jsonl').open('w') as fi, (OFF/f'{split}.jsonl').open('w') as fo:
            for i,(h,span,meta) in enumerate(items,start):
                put(fi,dict(case=i,**span))
                put(fo,dict(case=i,digest=h,**meta))
                names.append(meta['category'] if not meta['abstain'] else 'abstention')
        split_stats[split]=dict(Counter(names))
    # This order is fixed before running any method. Abstentions have no positive evidence target.
    sample=sorted((sha('17|semantic|'+m['id']),i) for i,(_,_,m) in enumerate(index) if i>=12 and not m['abstain'])[:20]
    writejson(OFF/'sample.json',[dict(case=i,digest=h) for h,i in sample])
    out = dict(sha256=SOURCE_SHA, bytes=SOURCE.stat().st_size, roles=dict(counts),
               diagnostics=dict(totals), splits=split_stats, semantic_cases=[i for _,i in sample])
    writejson(P/'manifest.json',out)
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    prepare()
