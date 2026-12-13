"""Render the independent annotated pilot targets. Read no QA or method outputs."""
import json, collections, pathlib
here = pathlib.Path(__file__).parent
rows = []
counts = collections.Counter()
for row in (here/'pilot_sources.tsv').read_text().splitlines():
    key, flags, text = row.split(' ',2)
    session, turns = key.split('.')
    counts[int(session)]+=1
    rows.append(dict(session=int(session), id=f"P{session}.{counts[int(session)]:03d}",
                     source=[f"D{session}:{n}" for n in turns.split(',')],
                     text=text, flags=[] if flags=="-" else flags.split(',')))
assert len({r["text"] for r in rows})==len(rows)
assert len({r["id"] for r in rows})==len(rows)
if (here.parent/'inputs/conv-41.json').exists():
    s = json.loads((here.parent/'inputs/conv-41.json').read_text())
    for row in rows:
        assert set(row['source']) <= {u['dia_id'] for u in s[row['session']-1]['turns']}
    print("Validated all IDs")
print(counts, len(rows))
(here/'conv-41-pilot.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
