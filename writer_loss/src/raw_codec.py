"""Separate reversible speaker-switch control, same passages and rankings."""
from views import *
from codec import dialogue,decode,restore,snapshot_bytes
def run():
    out=[]
    for h in TEST:
        state='';events=''
        for row in trace(h,'Raw'):
            t=now()
            decoded=decode(state) if state else []
            state=dialogue(decoded+memory.unpack(row['delta']))
            b=snapshot_bytes(state);elapsed=1000*(now()-t)
            events+=row['delta'];expected=memory.unpack(events)
            assert restore(b)==(state,b'') and decode(state)==expected
            out.append(dict(h=h,t=row['t'],tokens=memory.tokens(state),body=len(state.encode()),packed=len(b),prior_tokens=row['tokens'],ms=elapsed,sha=sha(state)))
        assert memory.passages(decode(state))==records(h,'Raw')
        path=Path('deployment')/(h+'.z');path.parent.mkdir(exist_ok=True);path.write_bytes(b)
    table('tables/switch_steps.csv',out)
    v=[u[-1] for u in group(out,'h').values()]
    table('tables/switch.csv',v)
    print({k:avg(v,k) for k in ['tokens','body','packed','prior_tokens']})
    assert abs(avg(v,'tokens')-17907)<1
if __name__=='__main__':run()
