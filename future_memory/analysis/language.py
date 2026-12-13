"""Reproduce results/lang from frozen reader outputs and two masked reviews.

Run from the study directory with ./run analysis/language.py. No models loaded.
"""
from pathlib import Path
from lib9 import avg, group, interval, means, read, rows, table
from views import variants
from audit_lock import require_masks
from grading import norm

OUT = Path('results/lang')
OUT.mkdir(exist_ok=True)
METRICS = ('hit', 'semantic', 'strict_all')
METHODS = ('raw', 'recent', 'long', 'cues', 'atom', 'event', 'graph', 'journal')


def save(name, data):
    table(OUT / (name + '.csv'), data)


def index(data, *keys):
    lookup = {tuple(r[k] for k in keys): r for r in data}
    assert len(lookup) == len(data)
    return lookup


def cases():
    gold = read('natural/locked.json')
    answers = rows('results/text.csv')
    values = index(rows('natural/blind_values.csv'), 'id', 'prediction')
    grades = index(rows('natural/value_review.csv'), 'code')
    assert set(values) == {(r['id'], r['prediction']) for r in answers}
    assert set(grades) == {(v['code'],) for v in values.values()}
    assert len(grades) == len(values)
    for r in answers:
        i = r['id']
        g = gold[i]
        v = values[i, r['prediction']]
        assert v['target'] == g['target'] == r['gold']
        assert g['panel'] == r['panel'] and int(r['include']) == g['include']
        assert int(r['strict']) == (norm(r['prediction']) in g['strict'])
        assert int(r['hit']) == (norm(r['prediction']) in g['accept'])
        r.update(cluster=i[:-1], strict_all=int(r['strict']))
        if g['include']:
            r.update(hit=int(r['hit']), semantic=int(grades[v['code'],]['ok']), value_code=v['code'])
    main = [r for r in answers if r['base'] == '1']
    assert set(index(main, 'id', 'method')) == {(i, m) for i in gold for m in METHODS}
    assert {i for i, g in gold.items() if not g['include']} == {'d01n'}
    return main, [r for r in answers if r['include'] == '1'], gold


def comparison(panel, method, score, counts, baseline):
    assert counts.keys() == baseline.keys()
    delta = [counts[k] - baseline[k] for k in sorted(counts)]
    return dict(panel=panel, method=method, score=score, clusters=len(counts),
                wins=sum(d > 0 for d in delta), losses=sum(d < 0 for d in delta),
                **interval(delta))


def performance(main):
    summaries, comparisons, twins, both = [], [], [], []
    for (panel, m), full in group(main, 'panel method').items():
        a = [r for r in full if r['include'] == '1']
        summaries.append(dict(panel=panel, method=m, n=len(a), all_n=len(full),
                              strict_all=sum(r['strict_all'] for r in full),
                              locked=sum(r['hit'] for r in a), semantic=sum(r['semantic'] for r in a),
                              added=sum(r['semantic'] > r['hit'] for r in a),
                              removed=sum(r['semantic'] < r['hit'] for r in a),
                              unknown=sum(int(r['unknown']) for r in a),
                              literal=sum(int(r['literal']) for r in a),
                              **means(a, 'bytes zlib tokens writer_in writer_out writer_ms reader_in reader_out reader_ms')))
        if panel == 'pairs':
            for (pair,), worlds in group(a, 'cluster').items():
                x, y = sorted(worlds, key=lambda r: r['id'])
                assert x['id'] == pair+'a' and y['id'] == pair+'b' and x['gold'] != y['gold']
                twins.append(dict(pair=pair, method=m, gold_a=x['gold'], gold_b=y['gold'],
                                  pred_a=x['prediction'], pred_b=y['prediction'],
                                  same=int(norm(x['prediction']) == norm(y['prediction'])),
                                  **{s: x[s]*y[s] for s in METRICS}))
    for (panel,), a in list(group(main, 'panel').items()) + [(('follow_mean',), [r for r in main if r['panel'].startswith('follow')])]:
        for score in METRICS:
            by_method = {m: {k: avg(r[score] for r in b) for (k,), b in group(data, 'cluster').items()}
                         for (m,), data in group([r for r in a if r['include'] == '1' or score == 'strict_all'], 'method').items()}
            for m, rates in by_method.items():
                comparisons.append(dict(comparison(panel, m, score, rates, by_method['raw']),
                                        accuracy=avg(rates.values())))
    for score in METRICS:
        by_method = {m: {r['pair']: r[score] for r in data} for (m,), data in group(twins, 'method').items()}
        for m, rates in by_method.items():
            both.append(dict(comparison('both', m, score, rates, by_method['raw']),
                             successes=sum(rates.values()), accuracy=avg(rates.values()),
                             same_prediction=sum(r['same'] for r in twins if r['method'] == m)))
    save('scores', summaries)
    save('vs_raw', comparisons)
    save('pair_cases', twins)
    save('both', both)


def evidence(included):
    answers = index(included, 'id', 'method')
    audit = read('results/audit_map.json')
    packets = read('natural/audit_inputs.json')
    support = index(rows('natural/support.csv'), 'code')
    assert len(audit) == len(packets) == len(support)
    assert {tuple(x) for x in audit} == {(r['id'], r['method']) for r in included
            if r['base'] == '1' and ((r['panel'] == 'native' and int(r['id'][1:3]) % 2 == 0)
            or (r['panel'] == 'follow2' and int(r['id'][1:3]) % 4 == 0))}
    detailed, summary = [], []
    for code, (i, m) in enumerate(audit):
        packet, grade = packets[code], support[str(code),]
        r = answers[i, m]
        assert packet['code'] == code and packet['id'] == i
        assert len(packet['memory'].encode()) == int(r['bytes'])
        assert grade['grade'] in ('yes', 'absent', 'partial', 'wrong')
        detailed.append({**r, **grade, 'memory': packet['memory']})
    for (panel,), a in list(group(detailed, 'panel').items()) + [(('combined',), detailed)]:
        for (m,), b in list(group(a, 'method').items()) + [(('all',), a)]:
            counts = {g: sum(r['grade'] == g for r in b) for g in ('yes', 'absent', 'partial', 'wrong')}
            for s in ('hit', 'semantic'):
                good = sum(r[s] for r in b if r['grade'] == 'yes')
                false = sum(r[s] for r in b if r['grade'] != 'yes')
                summary.append(dict(panel=panel, method=m, score=s, n=len(b), **counts,
                                    supported_hits=good, sufficient_misses=counts['yes']-good,
                                    unsupported_hits=false, insufficient_misses=len(b)-counts['yes']-false))
    save('audit_cases', detailed)
    save('support', summary)


def interventions(included, gold):
    histories = read('writers.json')
    features = rows('results/features.csv')
    signals = [k for k in features[0] if k not in ('id', 'pos')]
    feats = index(features, 'id', 'pos')
    records = []
    for (i,), a in group([r for r in included if r['panel'] == 'native'], 'id').items():
        raw, = [r for r in a if r['method'] == 'raw']
        h = histories[i]
        options = variants(h, True)
        assert {r['method'] for r in a if r['base'] == '0'} == set(options)-{'raw','long','recent','cues'}
        assert set(gold[i]['witness']) <= set(range(len(h)))
        for r in a:
            if r['base'] != '0':
                continue
            m = r['method']
            if m.startswith('del'):
                pos = int(m[3:])
                removed, kind = h[pos], 'turn'
                f = {s: float(feats[i, str(pos)][s]) for s in signals}
            else:
                before, after = options['raw'], options[m]
                start = next(k for k in range(len(after)+1) if k == len(after) or before[k] != after[k])
                removed, kind = before[start:start+len(before)-len(after)], m
                assert before[:start]+before[start+len(removed):] == after
                pos, f = before[:start].count('\n'), {}
            records.append(dict(id=i, kind=kind, pos=pos, witness=int(pos in gold[i]['witness']),
                                removed=removed, gold=r['gold'], raw_pred=raw['prediction'],
                                pred=r['prediction'], raw_hit=raw['hit'], hit=r['hit'],
                                raw_semantic=raw['semantic'], semantic=r['semantic'], **f))
    impact, per_history = [], []
    categories = list(group(records, 'kind').items()) + [
        ((f'turn_witness_{w}',), [r for r in records if r['kind']=='turn' and r['witness']==w]) for w in (0,1)]
    for (kind,), a in categories:
        for s in ('semantic', 'hit'):
            by_history = []
            for (i,), b in group(a, 'id').items():
                raw = b[0]['raw_'+s]
                flips = sum(r[s] != raw for r in b)
                by_history.append(dict(kind=kind, score=s, id=i, raw=raw, n=len(b), flips=flips,
                                       fraction=flips/len(b)))
            per_history.extend(by_history)
            for (raw,), b in group(by_history, 'raw').items():
                n, flips = sum(x['n'] for x in b), sum(x['flips'] for x in b)
                impact.append(dict(kind=kind, score=s, effect='loss' if raw else 'rescue',
                                   histories=len(b), affected=sum(x['flips']>0 for x in b),
                                   n=n, flips=flips, rate=flips/n, macro=avg(x['fraction'] for x in b)))
    save('edits', records)
    save('effects_by_history', per_history)
    save('effects', impact)
    rankings(records, signals)


def rankings(records, signals):
    per_history, summary = [], []
    for (i,), a in group([r for r in records if r['kind']=='turn'], 'id').items():
        for task in ('loss', 'witness'):
            if task == 'loss' and not a[0]['raw_semantic']:
                continue
            y = [1-r['semantic'] if task == 'loss' else r['witness'] for r in a]
            p = [r for r, z in zip(a, y) if z]
            n = [r for r, z in zip(a, y) if not z]
            for signal in signals:
                scores = [(x[signal] > z[signal]) + .5*(x[signal] == z[signal]) for x in p for z in n]
                per_history.append(dict(id=i, task=task, signal=signal, pos=len(p), neg=len(n),
                                        ties=scores.count(.5), auc=avg(scores)))
    for (task, signal), a in group(per_history, 'task signal').items():
        usable = [r['auc'] for r in a if r['auc'] is not None]
        ci = interval(usable)
        summary.append(dict(task=task, signal=signal, eligible=len(a), informative=len(usable),
                            auc=ci['delta'], lo=ci['lo'], hi=ci['hi']))
    save('auc_by_history', per_history)
    save('auc', summary)


if __name__ == '__main__':
    require_masks('natural/packets.json','natural/locked.json','natural/audit_inputs.json','natural/blind_values.csv')
    main, included, gold = cases()
    save('cases', included)
    performance(main)
    evidence(included)
    interventions(included, gold)
    print('Included reader outputs:', len(included), 'across', len({r['id'] for r in included}), 'probes')
