from retrieval import *
# Exploratory treatment does not alter any primary call, order, or stopping rule.
x=read('analysis/retrieval/contexts.json');q=read('queries.json')
old=read('contexts.json');extra={};lut={}
for i,vs in x.items():
    lut[i]={}
    for m,v in vs.items():
        assert cost(v.encode())<=192
        msg='Earlier memory\n'+v+'\nNew request\n'+q[i]['turn']
        k=unique(msg);lut[i][m]=k
        if k not in old:extra[k]=msg
        else:assert old[k]==msg
dump('extra.json',extra);dump('supplement.json',lut)
print(len(extra),'additional calls')
