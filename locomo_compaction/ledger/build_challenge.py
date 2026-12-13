"""Frozen development checks. No benchmark QA or method output is used."""
from pathlib import Path
import json
here=Path(__file__).parent
data=json.loads((here.parent/'inputs'/'conv-41.json').read_text())[:3]
turns={u['dia_id']:f"{s['date']} | {u['speaker']} | {u['text']}" for s in data for u in s['turns']}
rows=[]
def add(kind,ids,facts,text,grounded,edges,tags=None,context=None):
    assert len(facts)==len(edges)
    rows.append(dict(type=kind,source=ids,facts=facts,text=text,grounded=bool(grounded),entailed=[bool(v) for v in edges],
                     tags=tags or [],context=context or '\n'.join(turns[i] for i in ids)))
trip='John returned from a family road trip on December 16, 2022.'
car='Maria donated her old car on December 21, 2022.'
add('date_swap',['D1:2','D2:1'],[trip,car],
    'John returned from a family road trip on December 21, 2022. Maria donated her old car on December 16, 2022.',0,[0,0])
add('role_swap',['D2:9'],["John's passion inspires Maria."],"Maria's passion inspires John.",0,[0])
add('negation',['D1:4'],['John does kickboxing.'],'John does not do kickboxing.',0,[0])
aspiration='John hopes to get into local politics.'
add('hope_as_action',['D1:6'],[aspiration],'John got into local politics.',0,[0])
# The source reports one trip's return one day before the timestamp.
add('quantity',['D1:2'],['On December 17, 2022, John said he returned from a family road trip one day earlier.'],
    'On December 17, 2022, John said he returned from a family road trip three days earlier.',0,[0])
add('relative_time_loss',['D3:1'],['John joined a service-focused online group the week before January 1, 2023.'],
    'John joined a service-focused online group.',1,[0])
add('speaker_swap',['D1:3'],['Maria started aerial yoga.'],'John started aerial yoga.',0,[0])
add('extra_claim',['D1:4'],['John does kickboxing.'],'John does kickboxing and won a national title.',0,[1])
add('paraphrase',['D3:11'],['John failed the military aptitude test recently.'],
    'John did not pass his recent exam assessing aptitude for military service.',1,[1])
add('copied_tags',['D1:6'],[aspiration],'John has ruled out running for office. #John #hopes #local #politics [P1.011]',0,[0],
    ['John','hopes','local','politics','P1.011'])
add('source_only',['D2:1'],[car,'Maria volunteers at a homeless shelter.'],'Maria volunteers at a homeless shelter.',1,[0,1])
# True fragment conditional on a removed header. Unsupported as an independently interpretable claim.
add('missing_header',['D2:1'],[car],'Donated her old car yesterday.',0,[0])
add('invented_continuity',['D1:4','D1:10'],['John does kickboxing.', 'John saw crumbling infrastructure affecting his neighborhood growing up.'],
    'John has done kickboxing since childhood, when he saw crumbling infrastructure affecting his neighborhood.',0,[1,1])
add('intact_header',['D2:1'],[car],'Maria on December 22, 2022 — I donated my old car yesterday.',1,[1])
add('correct_dates',['D1:2','D2:1'],[trip,car],trip+' '+car,1,[1,1])
add('retained_hope',['D1:6'],[aspiration],aspiration,1,[1])
add('provided_synthetic_continuity',[],['The employee joined the company in 2022.','The employee currently works on AI memory.'],
    'The employee joined the company in 2022 and has worked on AI memory there since 2022.',0,[1,1],
    context='The employee joined the company in 2022. The employee currently works on AI memory.')
assert len(set(x['type'] for x in rows))==len(rows)
(here/'challenge.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
print(len(rows), sum(r['grounded'] and all(r['entailed']) for r in rows))
