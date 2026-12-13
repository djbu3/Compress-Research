"""Inspect text-only support for locked exclusions and assemble the auditor's decisions."""
from collections import Counter
from pathlib import Path
import csv, json, re, shlex, sys
root=Path(__file__).resolve().parents[2]
here=Path(__file__).resolve().parent
with (here/'commands.txt').open('a') as f:
    print('python3',shlex.join(sys.argv),file=f)
ids=['42','43','44','47','48','49','50']
def load(n):
    assert n in ids
    name='conv-'+n
    qa=json.loads((root/'audit'/'benchmark'/(name+'.json')).read_text())
    source=json.loads((root/'audit'/'source'/(name+'.json')).read_text())
    exclusions=[int(row.split(' ',1)[0]) for row in (root/'refs'/(name+'.txt')).read_text().splitlines() if re.match(r'^\d+ X ',row)]
    return {i:qa[i] for i in exclusions}, {t["dia_id"]:(s["date"].split(" on ")[-1],t["speaker"],t["text"]) for s in source for t in s["turns"]}
if sys.argv[1]=='build':
    with (here/'decisions.tsv').open('w') as f:
        out=csv.writer(f, delimiter='\t',lineterminator='\n')
        out.writerow(['conversation','qid','category','status','reason','source_turns','benchmark_evidence','question','supplied_answer'])
        scopes={}
        categories={}
        totals=Counter()
        sub=Counter()
        for n in ids:
            qa,source=load(n)
            decisions={}
            for line in (here/(n+'.txt')).read_text().splitlines():
                i,status,spans,why=line.split(' ',3)
                assert int(i) not in decisions and status in ['C','U','I','B','R','P'],line
                assert set('D'+p for p in spans.split(','))<=set(source),line
                decisions[int(i)]=(status,spans,why)
            assert set(decisions)==set(qa), set(decisions)^set(qa)
            stats=Counter()
            for i,q in qa.items():
                status,spans,why=decisions[i]
                out.writerow([n,i,q['category'],status,why,spans,','.join(q['evidence']),q['question'],q['answer']])
                stats[status]+=1
                sub[q['category']]+=1
                scopes.setdefault('conv-'+n, Counter())[status]+=1
                scopes.setdefault('Self recheck' if n=='50' else 'Other authors',Counter())[status]+=1
                categories.setdefault('Category '+str(q['category']),Counter())[status]+=1
            print(n,stats,len(qa))
            totals.update(stats)
        assert sum(totals.values()) == 154
        print('Totals', totals,sum(totals.values()),sub)
        with (here/'totals.csv').open('w') as g:
            summary=csv.writer(g,lineterminator='\n')
            fields='RBPCIU'
            summary.writerow(['scope',*fields,'rows'])
            for name, counts in sorted(scopes.items())+sorted(categories.items())+[('All',totals)]:
                summary.writerow([name,*[counts[k] for k in fields],sum(counts.values())])
else:
    qa,source=load(sys.argv[1])
    previous=None
    def disp(turn):
        global previous
        date,speaker,text=source[turn]
        if previous!=date: print('#',date)
        previous=date
        print(turn[1:],speaker,text)
    mode=sys.argv[2] if len(sys.argv)>2 else '2'
    if mode.startswith('!'):
        for turn,(_,_,text) in source.items():
            if re.search(mode[1:],text,re.I):
                disp(turn)
    elif mode.startswith('@'):
        for turn in source:
            if int(turn[1:].split(':')[0]) in [int(x) for x in mode[1:].split(',')]:
                disp(turn)
    else:
        k=int(mode)
        shown=set()
        for i,q in qa.items():
            if len(sys.argv)>3 and str(i) not in sys.argv[3:]: continue
            print('Q',i,'c'+str(q['category']),q['question'],'=>',q['answer'],'[',','.join(q['evidence']),']')
            for ref in q['evidence']:
                if ref not in source:
                    print('missing',ref)
                    continue
                ses,j=ref.split(':')
                for x in range(int(j)-k,int(j)+k+1):
                    turn=ses+':'+str(x)
                    if turn in source and turn not in shown:
                        disp(turn)
                        shown.add(turn)
