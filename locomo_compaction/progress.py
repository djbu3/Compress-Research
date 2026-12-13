from pathlib import Path
import json,sys,collections,time
for f in sys.argv[1:]:
    for p in sorted(Path(f).glob('conv-*/*_*')):
        files=sorted(p.glob('*.json'))
        if not files:continue
        logs=[json.loads(q.read_text()) for q in files]
        print(p.parent.name,p.name,len(files),logs[-1]['tokens'],round(sum(x['seconds'] for x in logs)/len(files),1),dict(collections.Counter(e.split(':')[0] for x in logs for e in set(x['errors']))))
