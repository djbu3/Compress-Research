from frame import load
import sys
data=load()
for token in sys.argv[1:]:
    number,sess,beg,end=map(int,token.split(':'))
    for t in data['conv-'+str(number)][sess-1]['turns'][beg-1:end]:
        print(number,t['dia_id'],t['speaker'],t['text'])
