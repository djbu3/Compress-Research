"""Offline adjacent retention and endpoint loss attribution. No lookups by construction or question search."""
from metrics import *
def life(convs):
    summary=[];traces=[];dropped=[]
    for c in convs:
        series=collections.defaultdict(lambda:collections.defaultdict(list))
        for row in rows(c,'auto'):
            run,arm,step=row['key'].split('/')
            if run in ('policy','paired'):continue
            for q in row['results']:
                if q['kind']=='positive':series[run,arm][q['q']].append((int(step),q['status']))
        for (run,arm),items in series.items():
            pp=dict(conv=c,run=run,arm=arm)
            stats=collections.Counter()
            for i,vals in items.items():
                ks,states=zip(*vals);assert list(ks)==list(range(min(ks),max(ks)+1))
                full=''.join(s[0] for s in states)
                yes=[v=='E' for v in full]
                n=len(full);a=next((j for j,v in enumerate(yes) if v),None)
                stats['questions']+=1
                stats['first']+=yes[0];stats['at_end']+=yes[-1]
                stats['never']+=a is None;stats['lost']+=a is not None and not yes[-1]
                stats['gained_late']+=a is not None and a>0
                stats['uninterrupted']+=a is not None and all(yes[a:])
                stats['recovered']+=a is not None and yes[-1] and not all(yes[a:])
                stats['held_pairs']+=sum(yes[:-1]);stats['kept_pairs']+=sum(prev and now for prev,now in zip(yes,yes[1:]))
                for horizon in (1,3,5,10):
                    if yes[0] and n>horizon:
                        stats[f'h{horizon}_n']+=1;stats[f'h{horizon}_kept']+=yes[horizon]
                traces.append(dict(**pp,qid=i,eligible_from=ks[0],through=ks[-1],first_yes='' if a is None else ks[a],
                     full=full,**{m:''.join(s[j] for s in states) for j,m in enumerate(METRICS) if j}))
            assert stats['at_end']+stats['never']+stats['lost']==stats['questions']
            keys='questions first at_end never lost gained_late uninterrupted recovered held_pairs kept_pairs h1_n h1_kept h3_n h3_kept h5_n h5_kept h10_n h10_kept'.split()
            summary.append(dict(**pp,**{k:stats[k] for k in keys}))
    table('tables/auto/lifetimes.csv',traces);table('tables/auto/life_by_conversation.csv',summary)
    panel=[]
    for by,g in grouped([s for s in summary if s['conv'] in MAIN],['arm']):
        d={k:sum(r[k] for r in g) for k in keys}
        for metric,den in [('first','questions'),('at_end','questions'),('kept_pairs','held_pairs'),('never','questions'),('lost','questions')]+[(f'h{h}_kept',f'h{h}_n') for h in (1,3,5,10)]:
            rates=[pc(r[metric],r[den]) for r in g if r[den]]
            d['rate_'+metric]=mean(rates) if rates else None;d['valid_'+metric]=len(rates)
        panel.append(dict(**by,**d))
    if panel:table('tables/auto/life.csv',panel)
if __name__=='__main__':life(sys.argv[1:] or MAIN+SPLIT['dev'])
