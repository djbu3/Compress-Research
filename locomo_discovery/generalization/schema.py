from projection import SOURCE, binary_json
from collections import Counter
from datetime import datetime
def stamp(x):
    return datetime.strptime(x, '%Y/%m/%d (%a) %H:%M')
counter=Counter()
for start,size,r in binary_json(SOURCE):
    ids=r['haystack_session_ids']
    dates=r['haystack_dates']
    gold=set(r['answer_session_ids'])
    marked={sid for sid,s in zip(ids,r['haystack_sessions']) if any(t.get('has_answer') for t in s)}
    c=Counter(ids)
    if len(c)!=len(ids):
        counter['duplicate sessions']+=1
        counter['duplicate targets']+=int(any(c[s]>1 for s in gold))
    if not r['question_id'].endswith('_abs') and marked!=gold:
        counter['mismatch_'+r['question_type']]+=1
        counter['missing flags']+=int(bool(gold-marked))
        counter['extra flags']+=int(bool(marked-gold))
    parsed=[stamp(x) for x in dates]
    qt=stamp(r['question_date'])
    if parsed!=sorted(parsed):
        if counter['chronology']<3:
            print('date mismatch',next((a,b) for a,b in zip(dates,dates[1:]) if stamp(a)>stamp(b)))
        counter['chronology']+=1
    counter['future_session']+=int(any(x>qt for x in parsed))
    counter['future_target']+=int(any(x>qt for x,s in zip(parsed,ids) if s in gold))
    counter['repeat_dates']+=int(len(set(parsed))!=len(parsed))
    counter['max_marks']=max(counter['max_marks'], sum(t.get('has_answer') is True for s in r['haystack_sessions'] for t in s))
print(counter)
