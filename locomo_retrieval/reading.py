"""Verify supplemental packets against saved output then join blind passages."""
from support import *
import collections
def supplemental(c,ref,part):
    merged={}
    for folder in sorted(Path('extra').glob(c+'_*')):
        tag=folder.name
        key=read('extra/keys/'+tag+'.json');labels=read(folder/'manual.json')
        assert key['ref_hash']==ref['ref_sha256']
        facts=(folder/'facts.txt').read_text().splitlines()
        assert facts==[f"{i} {ref['atoms'][aid]}" for i,aid in enumerate(key['atoms'],1)]
        assert set(labels)==set(key['arms'])
        for k,names in key['arms'].items():
            for name in names:
                row=next(s for s in part['rows'] if s['key']==name)
                assert (folder/(k+'.txt')).read_text().splitlines()==[f"{i} {part['records'][n]}" for i,n in enumerate(row['ids'],1)]
                assert name not in merged
                merged[name]={key['atoms'][int(i)-1]:(v['yes'],v['conflict']) for i,v in labels[k].items()}
    return merged
