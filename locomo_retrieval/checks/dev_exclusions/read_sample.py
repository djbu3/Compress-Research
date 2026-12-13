"""Show raw QA, references and evidence for fixed review scope. No scores."""
from pathlib import Path
import json,hashlib,re,sys
base=Path('checks/dev_exclusions')
def read_files(n):
    c='conv-'+str(n)
    qa=json.loads(Path('audit/benchmark',c+'.json').read_text())
    ses=json.loads(Path('audit/source',c+'.json').read_text())
    refs={int(line.split()[0]):line.partition(' ')[2] for line in Path('refs',c+'.txt').read_text().splitlines() if line}
    byid={r['dia_id'][1:]:(s['date'],r) for s in ses for r in s['turns']}
    return c,qa,refs,byid
def select(n):
    c,qa,refs,byid=read_files(n)
    assert set(refs)==set(range(len(qa)))
    x=[i for i,v in refs.items() if v.startswith('X ') and n!=50]
    pos=[i for i,v in refs.items() if not v.startswith(('X ','N '))]
    key=lambda i:hashlib.sha256(f'17|positive|{c}|{i}'.encode()).hexdigest()
    chosen=sorted(pos,key=key)[:10]
    return x,chosen,key
def show(byid,ids):
    last=''
    for k in ids:
        if k not in byid:
            print(k,'MISSING')
            continue
        date,r=byid[k]
        if date!=last:
            last=date
            print(' ',date)
        print(k,r['speaker'],r['text'],{kk:v for kk,v in r.items() if kk not in ('speaker','text','dia_id')} or '')
if __name__=='__main__':
    if sys.argv[1]=='manifest':
        lines=['conv\tqid\tset\tselection_sha256']
        for n in [26,30,41,50]:
            x,sel,key=select(n)
            for i in x:lines.append(f'conv-{n}\t{i}\tX\t-')
            for i in sel:lines.append(f'conv-{n}\t{i}\tpositive\t{key(i)}')
            print(n,x,sel)
        (base/'selection.tsv').write_text('\n'.join(lines)+'\n')
        raise SystemExit
    n=int(sys.argv[1])
    c,qa,refs,byid=read_files(n)
    x,sel,key=select(n)
    if sys.argv[2]=='find':
        show(byid,[k for k,(_,r) in byid.items() if re.search(sys.argv[3],r['text'],re.I)])
    elif sys.argv[2]=='session':
        show(byid,[k for k in byid if k.split(':')[0] in sys.argv[3:]])
    else:
        for i in (x if sys.argv[2]=='X' else sorted(sel)):
            print('\n',n, i,qa[i], '\n  ',refs[i])
            ev=[e.lstrip('D') for e in qa[i]['evidence']]
            if sys.argv[2]!='X':
                ev.extend(re.findall(r'(?<!\d)\d+:\d+',refs[i]))
            show(byid,list(dict.fromkeys(ev)))
