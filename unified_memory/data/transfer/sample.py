from pathlib import Path
import os,re,json,hashlib
CACHE=Path(os.environ.get('TM2_CACHE',Path.home()/'.cache/transfer10'))
def data(name):
 p=CACHE/(name+'.json');h=hashlib.sha256(p.read_bytes()).hexdigest()
 assert h+'  '+p.name in Path('tm2.sha256').read_text()
 return json.loads(p.read_text())
def speech(d):
 return [x['speaker'].title()+': '+x['text'] for x in d['utterances']]
if __name__=='__main__':
 for name in ('flights','hotels','music','sports'):
  out=[]
  for i,d in enumerate(data(name)):
   turns=speech(d);s=' '.join(turns)
   if not (14<=len(turns)<=26 and len(s.split())<260):continue
   if re.search(r"phone|@|my name|\d{5,}|address|my email|my number|account|\*\*\*|AUDIO|how may I address you|URL",s,re.I):continue
   change=len(set(re.findall(r'\b(?:instead|other|different|cheaper|change|first|second|third|rather|later|earlier|another|prefer|actually|no|better|next|less|most|more|last|cheapest|skip|previous)\b',s.lower())))
   out.append((-change,i,turns))
  out.sort()
  for score,i,h in out[:16]:
   print(name,i,score);print('\n'.join(str(j)+' '+t for j,t in enumerate(h)))
