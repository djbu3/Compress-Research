"""Readable per-atom data, including competing evidence and the relevant-ranked cutoffs."""
from metrics import *
from compare import status
def flat(mode,w):
    counts=collections.Counter()
    for c in MAIN+SPLIT['dev']:
        panel=read('audit/sets/'+c+'.json')
        for row in rows(c,mode):
            for q in row['results']:
                counts['questions']+=1
                item=panel['panel'][q['q']]
                for p,g in enumerate(item['paths'],1):
                    if g['first']>row['session']:continue
                    for a,cites in zip(g['atoms'],g['sources'],strict=True):
                        start=q['start'][str(a)]
                        ev=row['evidence'].get(str(a),[[],[]])
                        code=[status(start,cut) for cut in [10**8]+K+q['b_counts']]
                        w.writerow([c,row['key'],q['q'],q['kind'],item['benchmark']['question'],q['status'],p,g['first'],a,
                                panel['atoms'][a],' '.join(cites),json.dumps(ev[0]),json.dumps(ev[1]),*start,*code])
                        counts['claims']+=1
    print(mode,counts)
def panels():
    out=[]
    for c in MAIN+SPLIT['dev']:
        p=read('audit/sets/'+c+'.json')
        for q in p['panel']:
            r=q['benchmark']
            why=q['reason']
            if q['kind']=='negative' and not qualify(q,999):why='No concrete affirmative foil'
            out.append(dict(conv=c,qid=q['qid'],kind=q['kind'],category=r['category'],question=r['question'],
                       supplied_reference=r.get('answer',r.get('adversarial_answer')),benchmark_evidence=json.dumps(r['evidence']),
                       first=q['first'],reason=why,paths=json.dumps([[dict(atom=j,claim=p['atoms'][j],source=v) for j,v in zip(g['atoms'],g['sources'])] for g in q['paths']],ensure_ascii=False)))
    table('tables/panels.csv',out)
if __name__=='__main__':
    panels()
    for mode in sys.argv[1:]:
        path='tables/'+mode+'/facts.csv'
        with (open(path,'w',newline='') if mode=='review' else gzip.open(path+'.gz','wt',newline='',compresslevel=2)) as f:
            writer=csv.writer(f)
            writer.writerow(['conversation','key','qid','kind','question','question_status','alternative','eligible_session','atom','proposition','source','support_records','conflicting_records','first_support_rank','first_conflict_rank']+METRICS)
            flat(mode,writer)
