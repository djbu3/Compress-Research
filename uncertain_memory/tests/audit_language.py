"""Check Study 8 using only archived outputs and the Python standard library.

No imports from the study, model loading, network operations or result writes.
"""
import csv
import gzip
import hashlib
import json
import math
import random
import re
import zlib
from collections import defaultdict, Counter
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
NAMES = ('Nora', 'Owen')
N = [f'n{i:02}' for i in range(1, 73)]
C = [f'c{i:02}' for i in range(1, 49)]
ARMS = 'always raw factor both defer map packed wait1 wait2 wait3 confidence channel conflict simple error learn3 learn9 learn18 gap'.split()


def read(path):
    p = ROOT / path
    if p.suffix == '.csv':
        with p.open(newline='', encoding='utf8') as f:
            return list(csv.DictReader(f))
    data = p.read_bytes()
    return json.loads(gzip.decompress(data) if p.suffix == '.gz' else data)


def index(path, *keys):
    rows = read(path)
    out = {tuple(str(r[k]) for k in keys): r for r in rows}
    assert len(out) == len(rows), path
    return out


def check(row, **values):
    for key, expected in values.items():
        given = row[key]
        if isinstance(expected, float):
            assert math.isclose(float(given), expected, abs_tol=1e-10), (key, expected, given, row)
        else:
            assert str(given) == ('' if expected is None else str(expected)), (key, expected, given, row)


def parse(raw, slots):
    header = 'source name|relation|target name|month|status|confidence'
    lines = [s.strip().lower() for s in raw['text'].splitlines() if s.strip() and s.strip().lower() != header]
    cols = [s.strip().strip('.*@ ') for s in lines[0].split('|')] if len(lines) == 1 else []
    if len(cols) != 6:
        cols = ['?', 'unknown', '?', 'unknown', 'unknown', '']
    a, role, b, month, status, conf = cols
    if slots:
        role = {'family':'parent', 'guidance':'mentor', 'team':'partner'}.get(role, role)
    try:
        c = float(conf.strip('%')) / 100
    except ValueError:
        c = -1
    return dict(src=a.title(), dst=b.title(), role=role, status=status,
                month=month if month == 'unknown' else month.title(),
                conf=c if 0 <= c <= 1 else None, logconf=math.exp(fmean(raw['logp'])))


def check_outputs(texts):
    predictions = read('results/predictions.json')
    controls = read('results/controls.json')
    old = read('retired/controls/results/controls.json')
    assert set(controls) == {'hand','tiny','cue','nli'}
    for m, records in controls.items():
        assert records == predictions[m]
        assert set(records) == set(texts) - set(C)
        for i, r in records.items():
            prev = old[m][i].copy()
            if m in ('hand', 'tiny'):
                code = prev['dst']
                prev.update(dst=prev['role'], role=('mentor','partner','parent')[code] if isinstance(code, int) else code)
            assert prev == r
            if m == 'nli':
                p = r['nli_scores']
                assert len(p) == 11 and all(abs(sum(x)-1) < 1e-6 for x in p)
                best = lambda ix: max(ix, key=lambda k: p[k][1])
                accepted = lambda j: p[j].index(max(p[j])) == 1
                win = best(range(5, 11))
                month = best((3, 4))
                role = ('mentor','partner','parent')[(win-5) % 3]
                names = re.findall(r'@([a-zA-Z]+)', texts[i])
                a, b = names if win < 8 else names[::-1]
                check(r, src=a, dst=b, top_type=role, role=role if accepted(win) else 'unknown',
                      month=('January','April')[month-3] if accepted(month) else 'unknown',
                      status=('yes','maybe','no')[best(range(3))], entail=p[win][1])
                other = win+3 if win < 8 else win-3
                assert abs(r['conf']-p[win][1]/(p[win][1]+p[other][1])) < 2e-7
    q = read('prompt.json')
    slot_prompt = (ROOT / 'revised.txt').read_text().strip()
    events = {}
    original = set(texts) - set(C)
    intact = {i for i in original if not i.startswith('h')}
    count = 0
    for m, ids in [('event', intact), ('direct', original), ('readback', intact),
                   ('slots', set(texts)), ('prose_slots', set(N)), ('confirm_old', set(C))]:
        assert {p.stem for p in (ROOT / 'qwen' / m).glob('*.json')} == ids
        if m != 'event':
            assert set(predictions[m]) == ids
        for i in ids:
            r = read(f'qwen/{m}/{i}.json')
            user = events[i] if m in ('readback','prose_slots') else texts[i]
            system = q['event']
            if m == 'event':
                events[i] = r['text']
            else:
                names = sorted(re.findall(r'@([a-zA-Z]+)', texts[i]))
                system = slot_prompt if 'slots' in m else q['structured']
                system += ' The target pair in alphabetical order is ' + ' and '.join(names) + '.'
                assert parse(r, 'slots' in m) == predictions[m][i], (i, m)
            prompt = f'<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n'
            assert prompt == r['prompt'] and hashlib.sha256(prompt.encode()).hexdigest() == r['sha'], (m, i)
            count += 1
    assert count == 1080
    blind = index('natural/prose_blind.json', 'id')
    for i in N:
        assert blind[prose_id(i),]['text'] == events[i]
    print('Verified', count, 'prompts, emitted rows, control mappings, NLI decoding and blinded prose joins')
    return predictions


def prose_id(i):
    return hashlib.sha256(('prose'+i).encode()).hexdigest()[:10]


def grades(texts, pred, labels, reviews, kin):
    gold = {i: dict(group='natural' if i in N else 'confirmation', rel='parent', month=None,
                    status='yes', first_child=int(y == 0)) for i, y in labels.items()}
    gold.update({x['id']: x for x in read('controlled_key.json')})
    saved = index('results/language_rows.csv','method','id')
    assert len(saved) == 1512
    groups = defaultdict(list)
    for i, key in gold.items():
        panel = key['group']
        a, b = re.findall(r'@([a-zA-Z]+)', texts[i])
        if not key['first_child']:
            a,b = b,a
        for m, all_r in pred.items():
            if i not in all_r:
                continue
            r = all_r[i]
            row = saved.pop((m,i))
            pair = r['src'], r['dst']
            direction = pair == (a,b)
            role = r['role'] == key['rel']
            sign = r['status'] == key['status']
            month = r['month'] == key['month'] if key['month'] else None
            metrics = dict(direction=direction, reverse=pair == (b,a), valid=pair in ((a,b),(b,a)),
                           type_ok=role, sign=sign, time=month, abstain=r['role']=='unknown',
                           typed=None if panel=='opaque' else direction and role,
                           complete=None if panel=='opaque' else direction and role and sign and month is not False)
            check(row, group=panel, first=key['first_child'], gold_src=a, gold_dst=b,
                  gold_role=key['rel'], gold_month=key['month'], gold_status=key['status'], **metrics,
                  **{k:r.get(k) for k in ('src','dst','month','status','role','conf','logconf')})
            direct = reviews.get(i,{}).get('support') == 'direct'
            check(row,direct=direct,review=reviews.get(i,{}).get('child'))
            groups[panel,m].append(metrics)
            if direct:
                groups['direct58' if i in N else 'direct40',m].append(metrics)
    assert not saved
    agg = index('results/language.csv','panel','method')
    assert groups.keys() == agg.keys()
    for k, rs in groups.items():
        values = {field:fmean(r[field] for r in rs) if rs[0][field] is not None else None for field in rs[0]}
        check(agg[k], n=len(rs), **values)
    for delta in read('results/language_paired.csv'):
        panel,metric = delta['panel'],delta['metric']
        base = groups[panel,delta['method']]
        reference = groups[panel,delta['ref']]
        check(delta,delta=fmean(a[metric]-b[metric] for a,b in zip(base,reference,strict=True)))
        if panel in ('natural','confirmation') and metric=='direction' and delta['ref']=='slots':
            print(panel, 'slots vs original',Counter(b[metric]-a[metric] for a,b in zip(base,reference)))
    print('Checked 1512 language rows and', len(groups), 'summary rows')

    prose = index('natural/prose_review.csv','id')
    event_rows = index('results/event_review.csv','id')
    for i in N:
        e = prose[prose_id(i),]
        check(event_rows.pop((i,)),label=NAMES[labels[i]],original=reviews[i]['child'],
              source_support=reviews[i]['support'],extracted=e['child'],event_support=e['support'],
              direct_match=int(e['support']=='direct' and e['child']==NAMES[labels[i]]))
    assert not event_rows
    oriented = index('results/orient_rows.csv','panel','method','id')
    assert len(oriented) == 984
    totals = index('results/orient.csv','panel','method')
    for (panel,m), row in totals.items():
        values = []
        for i in N if panel=='initial' else C:
            if m.startswith('event'):
                e = prose[prose_id(i),]
                p = e['child'] if m=='event_relaxed' or e['support']=='direct' else '?'
            elif m in ('kin_nli','cue'):
                p = NAMES[int(kin[i]['score'][1]>kin[i]['score'][0]) if m=='kin_nli' else 1-kin[i]['cue']]
            else:
                r = pred[m][i]
                p = r['src'] if {r['src'],r['dst']} == set(NAMES) else '?'
            review = reviews[i]
            correct = int(p==NAMES[labels[i]])
            match = int(p==review['child']) if review['support']=='direct' else None
            check(oriented.pop((panel,m,i)),prediction=p,correct=correct,valid=int(p!='?'),blind=match,support=review['support'])
            values.append((p!='?',correct,match))
        d = [r for r in values if r[2] is not None]
        check(row, n=len(values), hits=sum(x[1] for x in values), coverage=fmean(x[0] for x in values),
              correct=fmean(x[1] for x in values), direct_n=len(d), direct_labels=fmean(x[1] for x in d),
              direct_read=fmean(x[2] for x in d))
    assert not oriented
    print('Verified all orientation rows and',len(totals),'summaries')


def replay(pred, labels, reviews, kin):
    policy = read('results/policy.json')
    records = index('results/external_rows.json.gz','method','vis','rep','policy','id')
    worlds = index('results/external_worlds.csv','method','vis','rep','policy')
    named = index('results/named_control.csv','method','vis','rep','policy')
    assert len(worlds)==len(named)==456 and len(records)==32832
    totals = index('results/external.csv','method','vis','scope','policy')
    groups = defaultdict(list)
    counts = defaultdict(Counter)
    def guess(m,i):
        if m == 'kin_nli':
            x,y = kin[i]['score']
            p = x/(x+y)
            assert p == kin[i]['prob_nora']
            return int(y>x),max(p,1-p)
        r = pred[m][i]
        return (NAMES.index(r['src']) if {r['src'],r['dst']}==set(NAMES) else 2), r['conf'] or 0
    for run in read('results/external_states.json.gz'):
        m,v,r = run['method'],run['vis'],run['rep']
        gap = v=='gap'
        packets = [[],[],[],[]]
        obs = []
        for j,i in enumerate(N):
            idx = 'h'+i[1:] if gap else i
            initial,conf = guess(m,idx)
            later,_ = guess(m if gap else 'readback' if m=='direct' else 'prose_slots',i)
            rng = random.Random(f'{i}/{r}/S8')
            badge = rng.randrange(2)
            track = (r+j)%2
            conflict = initial != 1-kin[idx]['cue']
            err,gain = policy[f'{int(conf>=.8)}{track}{int(conflict)}']
            delay = 0
            c = counts[m,v]
            if rng.random() < (.9 if track else .15):
                c['opportunity'] += 1
                if later != 2:
                    delay = rng.choices([1,2,3,4],weights=[20,20,25,35])[0]
                    packets[delay-1].append([j,'badge',badge^later])
                    c['delivered'] += 1
                    c['new valid'] += initial == 2 and later==labels[i]
                    c['flipped right'] += initial != 2 and initial!=labels[i] and later==labels[i]
                    c['flipped wrong'] += initial==labels[i] and later!=labels[i]
            choices = dict(always=False,gap=gap,confidence=conf<.8,channel=bool(track),conflict=conflict,
                           simple=bool(track and conf<.8),error=err>.22,learn3=gain>.03,learn9=gain>.09,learn18=gain>.18)
            obs.append((initial,later,delay,choices))
        assert packets == run['packets']
        assert sorted(t['policy'] for t in run['traces'])==sorted(ARMS)
        name_accuracy = fmean((later if delay else initial) == labels[i]
                              for i,(initial,later,delay,_) in zip(N,obs,strict=True))
        for trace in run['traces']:
            arm = trace['policy']
            key = (m,v,str(r),arm)
            check(named.pop(key),exact=name_accuracy)
            data = []
            for j,(initial,later,delay,choices) in enumerate(obs):
                i = N[j]
                keep = choices.get(arm,True)
                until = int(arm[-1]) if arm.startswith('wait') else 4
                end = later if keep and 0 < delay <= until else initial
                a,b = int(initial==labels[i]),int(end==labels[i])
                assert (a,b)==(trace['raw0'][j],trace['raw1'][j])
                direct = reviews[i]['support']=='direct'
                score = dict(initial=a,final=b,change=b-a,kept=int(keep),helped=int(b>a),harmed=int(b<a))
                check(records.pop((*key,i)),direct=direct,**score)
                data.append(score)
                for view in (v,'mix'):
                    groups[m,view,'all',arm].append(score)
                    if direct:
                        groups[m,view,'direct',arm].append(score)
            sizes = [s.encode() for s in trace['states']]
            assert len(sizes)==5
            check(worlds.pop(key),initial=fmean(x['initial'] for x in data),exact=fmean(x['final'] for x in data),
                  avgbytes=fmean(map(len,sizes[:4])),zavg=fmean(len(zlib.compress(s,6)) for s in sizes[:4]),
                  b0=len(sizes[0]),bfinal=len(sizes[-1]))
    assert not records and not worlds and not named and groups.keys()==totals.keys()
    for k,rs in groups.items():
        check(totals[k], n=72 if k[2]=='all' else 58,delta=fmean(x['change'] for x in rs),
              **{field:fmean(x[field] for x in rs) for field in ('initial','final','kept','helped','harmed')})
    print('Verified 456 replays, 32832 item records and',len(totals),'external summaries')
    for k,c in counts.items():
        print(*k,dict(c))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    texts = {x['id']:x['text'] for x in read('stimuli.json')+read('natural/confirm.json')}
    reviews = {x['id']:x for x in read('natural/review.csv')+read('natural/confirmation_review.csv')}
    labels = {x['id']:1-x['first_child'] for x in read('natural/key.json')+read('natural/confirm_key.json')}
    assert set(labels)==set(reviews)==set(N+C)
    pred = check_outputs(texts)
    kin = read('results/kin.json')
    grades(texts,pred,labels,reviews,kin)
    replay(pred,labels,reviews,kin)
