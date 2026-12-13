"""Integrity checks of source realizations. These do not grade writer text."""
from pathlib import Path
import collections,datetime,json,re,hashlib
from seed import BASE,KINDS,hist,NAMES,PROGRAMS,TOWNS

def stamp(x):
    return datetime.datetime.strptime(x,'%d %B, %Y').date()

def verify(group,records,graphs):
    cells=collections.Counter()
    positions=collections.Counter()
    totals=collections.Counter()
    dates={};stories={};tags=collections.defaultdict(set);dupes=0
    for r,m in zip(records,graphs,strict=True):
        assert r['id']==m['id'] and r['id'].startswith(group+'-')
        story,part=r['id'].rsplit('-',1)
        assert int(part)==r['session']
        date=stamp(r['date'].split(' on ')[1])
        if story in dates:assert (date-dates[story]).days>=13
        dates[story]=date
        assert len({e['edge']['project'] for e in m['nodes']})==6
        who=set(t['speaker'] for t in r['turns'])
        assert len(who)==2 and len(r['turns'])==24
        assert all(x['speaker']!=y['speaker'] for x,y in zip(r['turns'],r['turns'][1:]))
        expect=set()
        for node in m['nodes']:
            g=node['edge'];a,b,*extra=node['turns']
            assert a+2==b and (not extra or extra==[b+2])
            key=story,node['slot'];signature=(g['actor'],g['project'],g['helper'],g['role'])
            assert stories.setdefault(key,signature)==signature
            assert g['kind'] not in tags[key] and g['helper'] not in who
            tags[key].add(g['kind'])
            assert 1<=(date-stamp(g['visit'])).days<=9
            assert g['order']==r['session']
            assert g['old']!=g['correct']
            kinds=[g['kind'],'place']+(['travel'] if extra else [])
            for t,k in zip(node['turns'],kinds,strict=True):
                assert t not in expect
                expect.add(t)
                speaker=r['turns'][t]['speaker']
                assert speaker==g['actor']
                x=r['turns'][t]['text']
                assert not re.search(r'\b[Aa] (indigo|emerald|ochre)\b',x)
                subset=[f for f in r['facts'] if f['turn']==t]
                assert all(f['kind']==k for f in subset)
                assert len(subset)==(2 if k in ('relation','correction') else 1)
                y=' '.join(f['text'] for f in subset)
                # Independent lexical and date checks. Additional context can be needed.
                if k=='date':
                    d=stamp(g['visit']);month=d.strftime('%B')
                    assert any(z in x for z in (g['visit'],f'{month} {d.day}, {d.year}'))
                    assert f'{month} {d.day}, {d.year}' in y
                if k=='intent':assert re.search("haven't|No promises",x) and 'undecided' in y
                if k=='negation':assert re.search("didn't|never",x) and 'did not' in y
                if k=='attribution':assert re.search('may|might|possible',x) and 'possible' in y
                for item in {'quantity':['count','objects'],'rare':['icon','shade'],
                             'relation':['helper','role'],'correction':['old','correct'],
                             'intent':['action'],'negation':['action'],
                             'attribution':['helper','guest'],'date':[],
                             'place':['location'],'travel':['transport']}[k]:
                    assert str(g[item]) in x and str(g[item]) in y
                if k not in ('place','travel'):assert g['project'] in x and g['project'] in y
                if k=='travel':assert g['location'] in y
                if k not in ('correction','attribution'):assert speaker in y
                cells[k]+=len(subset)
                positions[t]+=1
        assert len(expect)==14
        assert m['non_target']==sorted(set(range(24))-expect)
        assert set(f['turn'] for f in r['facts'])==expect
        for f in r['facts']: totals[f['text']]+=1
        dupes+=len(r['facts'])-len({f['text'] for f in r['facts']})
    assert all(len(v)==3 for v in tags.values())
    assert not dupes
    return {'sessions':len(records),'episodes':len(stories),'targets':sum(cells.values()),
            'primary_events':len(stories)*3,'facts_by_kind':dict(sorted(cells.items())),
            'target_turns_by_position':[positions[i] for i in range(24)],
            'distinct_target_sentences':len(totals)}

def read(label):
    return json.loads((BASE/(label+'.json')).read_text()),json.loads((BASE/(label+'_edges.json')).read_text())

def main():
    for line in (BASE/'FIXED.sha256').read_text().splitlines():
        h,f=line.split()
        assert hashlib.sha256((BASE/f).read_bytes()).hexdigest()==h
    for vals in [NAMES,TOWNS,[[x.split('|')[0] for x in q.splitlines()] for q in PROGRAMS]]:
        assert not set(vals[0])&set(vals[1])
    out={};seen=set()
    for l,n in [('seed',36),('control',18),('transfer',18)]:
        rs,gs=read(l)
        for h in range(n):
            rows,network=hist(l,h)
            assert rows==rs[3*h:3*h+3] and network==gs[3*h:3*h+3]
        targets={r['id'] for r in rs}
        assert not seen&targets and len(targets)==3*n
        seen|=targets
        out[l]=verify(l,rs,gs)
    # Exercise a concentrated and a flat error input in memory only.
    for weighted in (True,False):
        errors={k:(int(k=='quantity') if weighted else .2) for k in KINDS}
        vals=[];nodes=[]
        for h in range(18):
            a,b=hist('adaptive',h,errors)
            x,y=hist('control',h)
            for aa,xx,bb,yy in zip(a,x,b,y):
                assert aa['date']==xx['date']
                assert bb['non_target']==yy['non_target']
                for u,v in zip(bb['nodes'],yy['nodes']):
                    assert dict(u['edge'],kind=None)==dict(v['edge'],kind=None)
                if not weighted:
                    assert aa['turns']==xx['turns'] and aa['facts']==xx['facts']
            vals.extend(a);nodes.extend(b)
        verify('adaptive',vals,nodes)
        if weighted:
            assert sum(f['kind']=='quantity' for v in vals for f in v['facts'])>out['control']['facts_by_kind']['quantity']
    if (BASE/'adaptive.json').is_file():
        out['adaptive']=verify('adaptive',*read('adaptive'))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
