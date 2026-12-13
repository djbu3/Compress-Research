"""Encode blinded decisions. Integer spans are one-based lines. No source text used here."""
import json
from pathlib import Path
out=Path(__file__).parent
base=out.parent
A,P,C,U='APCU'
# Groups of five targets with a separate final three where eligible.
small47=[P,P,A,P,P, P,A,P,P,A, A,A,A,P,P]
medium47=[P,P,P,P,59, P,P,64,66,P, 116,P,A,P,28]
large47=[66,'69+72',67,P,P, 151,P,181,P,P, 320,316,411,P,'69+76+298+299+300']
d47=[
    small47+[P,A,A],
    small47,
    [P,16,P,P,A, A,A,A,A,A, A,A,A,A,11, A,P,A],
    medium47,
    medium47+[A,206,204],
    [P,A,A,C,A, P,A,A,A,P, P,A,A,A,P],
    large47,
    large47+[P,473,P],
    [P,A,A,C,A, P,A,A,A,P, A,A,A,A,A, P,P,2]
]
medium48=[P,21,P,P,55, A,C,P,P,A, 116,117,P,P,P]
large48=[P,70,P,P,150, A,P,P,'239+240',P, '307+308',P,406,P,404]
small48=[A,A,A,A,A, A,A,P,A,A, A,P,A,A,A]
short48=[P,P,A,P,P, P,P,A,P,A, A,P]
d48=[
    medium48,
    medium48+[A,171,171],
    large48,
    short48+[P,P,P,A,P,P],
    small48+[A,A,A],
    [P,P,'20+21',A,A, A,A,A,P,A, P,P,A,A,A, A,A,A],
    small48,
    short48+[P,3,P],
    large48+[A,485,483],
]
for c,labels in [(47,d47),(48,d48)]:
    name=f'conv-{c}'
    form=base/'labels'/f'{name}.json'
    data=json.loads(form.read_text())
    states=json.loads((base/'public'/name/'states.json').read_text())
    assert len(labels)==len(states)
    for i,judgments in enumerate(labels,1):
        key=f's{i:02d}'
        assert len(judgments)==states[key]['n']
        spans=[x for x in judgments if x not in (A,P,C,U)]
        seq=''.join('E' if x in spans else x for x in judgments)
        data['states'][key]=seq
        data['spans'][key]=spans
        print(name,key,seq,spans)
        for s in spans:
            for n in str(s).split('+'):
                assert states[key]['memory'].splitlines()[int(n)-1]
    frozen=json.dumps({k:data[k] for k in ('states','spans')},indent=2)+'\n'
    save=out/f'retention-{c}.json'
    if save.exists():
        assert frozen==save.read_text()
    else:
        save.write_text(frozen)
    form.write_text(json.dumps(data,indent=2)+'\n')
