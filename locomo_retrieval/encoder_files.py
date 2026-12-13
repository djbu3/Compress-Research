"""Rehydrate the exact CPU encoder files if missing. Existing nonmatching files stop the download."""
from support import *
import urllib.request,sys
spec=read('assets/encoder.json')
root=Path(sys.argv[1] if len(sys.argv)>1 else 'encoder')
root.mkdir(exist_ok=True,parents=True)
for name,digest in spec['checksums'].items():
    p=root/name
    if not p.exists():
        with urllib.request.urlopen(spec['sources'][name],timeout=180) as f:content=f.read()
        assert sha(content)==digest
        with p.open('xb') as h:h.write(content)
    assert sha(p.read_bytes())==digest,name
    print(p,digest)
