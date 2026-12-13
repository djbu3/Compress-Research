import sys
from screen import *
db = source(sys.argv[1])
for i in sys.argv[2:]:
 r,j=map(int,i.split(':'))
 print(i,' '.join(str(k)+t['speaker'][0]+' '+t['text'] for k,t in enumerate(db[r]['utterances'][:j+1])))
