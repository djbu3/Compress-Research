"""Optional lossless format for the normalized text stream. No reference or ranking inputs."""
from memory import *
import struct,zlib
def dialogue(rows):
    who=[];parts=[];d='';last=1
    for r in rows:
        a=DATE.match(r);assert a and a[2].startswith(' ')
        person,body=a[2][1:].split('| ',1)
        if person not in who:who.append(person)
        speaker=who.index(person);assert speaker<2
        if a[1]!=d:
            d=a[1];parts.append('@'+d)
        if last==speaker:body='='+body
        else:
            if body.startswith(('@','=','!')):body='!'+body
        parts.append(body);last=speaker
    assert len(who)==2 and not any('|' in i for i in who)
    return plain(['|'.join(who)]+parts)
def decode(w):
    head,*lines=w.splitlines();people=head.split('|');d='';last=1;out=[]
    for line in lines:
        if line.startswith('@'):d=line[1:];continue
        if line.startswith('='):body=line[1:]
        else:
            last=1-last;body=line[1:] if line.startswith('!') else line
        out.append(d+' '+people[last]+'| '+body)
    return out
def snapshot_bytes(text,keys=b''):
    # Raw UTF-8 or DEFLATE container. uint32 compressed length; trailing keys in codec-defined order.
    b=zlib.compress(text.encode(),level=6)
    return struct.pack('<I',len(b))+b+keys
def restore(blob):
    n=struct.unpack('<I',blob[:4])[0]
    return zlib.decompress(blob[4:4+n]).decode(),blob[4+n:]
def codec(cohort):
    out=[];times=[]
    for h in ids(cohort):
        rec=[];state=None
        for k,cur,w in stream(h,'raw'):
            t0=now();rows=(decode(state) if state else [])+cur
            state=dialogue(rows);blob=snapshot_bytes(state);t1=now()
            rec.extend(cur)
            assert restore(blob)==(state,b'') and decode(state)==rec
            times.append(dict(h=h,step=k,tokens=tokens(state),ms=1000*(t1-t0),bytes=len(blob)))
        assert plain(rec)==read(f'snap/{h}/raw.json')['memory']
        for name in ['raw','raw_all','switch','B1_F','JG_F','B1p_B','B1_B','JG_B','event_all','atom_all','event_density1000','event_diverse1500','event_diverse3000','event_diverse6000']:
            if name!='switch' and not Path('snap',h,name+'.json').exists():continue
            text=state if name=='switch' else read(f'snap/{h}/{name}.json')['memory']
            b=snapshot_bytes(text)
            assert restore(b)==(text,b'')
            path=Path('deployment',h,name+'.z');path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(b)
            t0=now()
            for _ in range(20):
                t,_=restore(b)
                if name=='switch':decode(t)
                elif name.startswith(('raw_','event_','atom_')):unpack(t)
                else:t.splitlines()
            out.append(dict(h=h,arm=name,tokens=tokens(text),utf8=len(text.encode()),zbytes=len(b),decode_ms=(now()-t0)*50))
    table(f'tables/codec_{cohort}.csv',out);table(f'tables/codec_{cohort}_steps.csv',times)
    for (name,),rs in group(out,'arm').items():log(name,*[round(np.mean([s[k] for s in rs]),2) for k in ('tokens','utf8','zbytes','decode_ms')])
if __name__=='__main__':codec(sys.argv[1])
