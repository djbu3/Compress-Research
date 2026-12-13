"""Check availability of explicit parent-child dyads in the earlier exposed LoCoMo histories. No grading."""
from pathlib import Path
import re,json
files=sorted((Path(__file__).resolve().parents[2]/'locomo_discovery/sources').glob('conv-*.json'))
mentions=[t['text'] for path in files for s in json.loads(path.read_bytes()) for t in s['turns']]
family=[s for s in mentions if re.search(r'\b(?:child(?:ren)?|sons?|daughters?|moms?|fathers?|dads?|mothers?|parents?)\b',s,re.I)]
names=re.compile(r"\b[A-Z][a-z]{1,20}\b")
eligible=[s for s in family if len(set(names.findall(s)))>=2]
print(len(files),'histories',len(mentions),'turns',len(family),'kinship terms',len(eligible),'at least two distinct capitalized words')
