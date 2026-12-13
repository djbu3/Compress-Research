"""Regenerate the frozen natural test. Run in data/native after fetching the pinned release."""
import io
from screen import *
# index in original source, index of incoming user turn (excluded from each prefix)
rows={'woz':[(1581,30),(3671,20),(59,27),(4415,16),(3527,19),(5080,16),
             (559,13),(4787,26),(5152,15),(3989,15),(3857,10),(2674,15)],
      'self':[(5309,20),(827,14),(7417,22),(441,16),(7021,20),(5857,18),
              (5185,14),(6473,18),(6827,18),(4713,14),(5497,12),(583,20)]}
def dump(f,b):
    p=HERE/f
    if p.exists():assert p.read_bytes()==b.encode('utf-8'),f
    else:p.write_bytes(b.encode('utf-8'))
def main():
    labels=json.loads((HERE/'annotations.json').read_text()) if (HERE/'annotations.json').exists() else {}
    h=[];x=[];ids=set();P=io.StringIO()
    c=csv.writer(P,lineterminator='\n')
    c.writerow(['id','file','row0','conversation_id','instruction_id','start0','incoming_index0'])
    for src,panel in rows.items():
        db=source(src)
        for i,t in panel:
            d=db[i];V=d['utterances']
            a=d['conversation_id']
            assert a not in ids and a not in excluded and (src=='woz' or i%2==1)
            ids.add(a)
            k=f'n{len(h)+1:02d}'
            c.writerow([k,src+'-dialogs.json',i,a,d['instruction_id'],0,t])
            turns=[u['speaker'].title()+': '+u['text'] for u in V[:t+1]]
            assert len(turns)==t+1 and turns[-1].startswith('User: ') and not skip.search(' '.join(turns))
            h.append(dict(id=k,turns=turns[:-1]))
            if labels:
                old,new,paths,reason=labels[k]
                assert all(p and max(p)<t and min(p)>=0 for p in paths)
                x.append(dict(id=k+'x',history=k,turn=turns[-1],kind='revision',target=old,new=new,paths=paths,reason=reason))
    dump('histories.json',json.dumps(h,ensure_ascii=False,indent=2)+'\n')
    dump('provenance.csv',P.getvalue())
    if labels:dump('test.json',json.dumps(x,ensure_ascii=False,indent=2)+'\n')
    print('prefixes',len(h),'probes',len(x),'total turns',sum(len(d['turns']) for d in h))
if __name__=='__main__':main()
