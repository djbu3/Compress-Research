"""Supplemental reviewer packets. Keep the original blind sample unchanged."""
from support import *
import packets,sys
def make(c):
    key=read('checks/keys/'+c+'.json');ref=read('audit/sets/'+c+'.json')
    rest=[i for i in range(len(ref['atoms'])) if i not in key['atoms']]
    path=Path('extended',c);path.mkdir(parents=True,exist_ok=True)
    (path/'facts.txt').write_text(''.join(f"{i} {ref['atoms'][a]}\n" for i,a in enumerate(rest,1)))
    for k in key['arms']:(path/(k+'.txt')).write_bytes(Path('checks',c,k+'.txt').read_bytes())
    emit('extended/keys/'+c+'.json',dict(arms=key['arms'],atoms=rest,ref_hash=ref['ref_sha256']))
    print(c,len(rest))
def validate(c):
    from unittest.mock import patch
    with patch('packets.Path',lambda *args:Path('extended' if args[0]=='checks' else args[0],*args[1:])):packets.validate(c)
if __name__=='__main__':
    for c in sys.argv[2:]:(make if sys.argv[1]=='make' else validate)(c)
