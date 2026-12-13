"""Reproduce the frozen blind panel from pinned Taskmaster-1 data. See TASKMASTER.md."""
import pathlib, os, json, csv, io, random, hashlib
ROOT = pathlib.Path(__file__).resolve().parent
CACHE = pathlib.Path(os.getenv('TM1_CACHE', '~/.cache/future9')).expanduser()
# Row, inclusive start, exclusive stop in the unmodified lists.
PANEL = {
    'woz': [(4133,10,21), (1391,11,21), (5341,0,13), (125,0,14),
            (4670,0,13), (449,0,13), (428,5,19), (2261,11,22),
            (3538,4,17), (306,3,17), (3390,6,19), (3738,0,14)],
    'self': [(639,6,20), (5527,4,17), (3370,3,17), (6512,3,17),
             (6170,0,14), (6887,3,17), (987,3,15), (607,1,15),
             (1458,0,14), (3083,1,15), (4746,0,14), (3997,0,14)]
}

def emit(name, data):
    dst = ROOT/name
    if dst.exists():
        if dst.read_bytes() != data.encode():
            raise RuntimeError(f"Refusing to change frozen {name}")
    else:
        dst.write_bytes(data.encode())

def main():
    hashes = {fname:h for line in (ROOT/'tm1.sha256').read_text().splitlines()
              for h,fname in [line.split()]}
    panel = []
    for src, rows in PANEL.items():
        fname = src+'-dialogs.json'
        content = (CACHE/fname).read_bytes()
        assert hashlib.sha256(content).hexdigest() == hashes[fname]
        db = json.loads(content)
        for row, start, stop in rows:
            dlg = db[row]
            turns = [x['speaker'].title()+': '+x['text'] for x in dlg['utterances'][start:stop]]
            assert len(turns) == stop-start <= 14
            assert sum(len(x.split()) for x in turns)<=240
            panel.append((turns, fname, row, dlg['conversation_id'], dlg['instruction_id'], start, stop))
    random.Random(915).shuffle(panel)
    assert len(set(x[3] for x in panel)) == len(panel) == 24
    blind = []
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['id','file','row0','conversation_id','instruction_id','start0','stop0_exclusive'])
    for n, (turns, *loc) in enumerate(panel, start=1):
        key=f'd{n:02}'
        blind.append({'id':key,'turns':turns})
        writer.writerow([key,*loc])
    emit('provenance.csv',out.getvalue())
    emit('blind.json',json.dumps(blind, ensure_ascii=False, indent=2)+'\n')

if __name__ == '__main__':
    main()
