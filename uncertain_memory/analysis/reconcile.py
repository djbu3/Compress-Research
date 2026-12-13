"""Post hoc sensitivity only. Guard valid predictions on intact reports."""
from external import *
from decisions import *
def modified(key,items,pk):
    # determine retained map rows solely at arrival
    flags=[int(o.guess==2 or (key=='gap_or_invalid' and '[gap]' in o.text)) for o in items]
    st=ser([fact(o)+([o.key] if b else []) for o,b in zip(items,flags)],'')
    charges=[]
    for t,p in enumerate(pk,1):
        charges.append(len(st));st=step(st,'map',t,p)
    return materialize(st),avg(charges),avg(flags)
def main():
    gold={z['id']:('Nora' if z['first_child'] else 'Owen') for z in read('natural/key.json')}
    rows0=[]
    for k,v,rep,items,packets in make_messages():
        for key in ('invalid','gap_or_invalid'):
            vals,bs,kept=modified(key,items,packets)
            rows0.append(dict(method=k,view=v,rep=rep,policy=key,kept=kept,bytes=bs,correct=avg(z!=None and z[0]==gold[f'n{i+1:02d}'] for i,z in enumerate(vals))))
    table('results/guard.csv',[dict(method=k,view=v,policy=key,**means(g,'kept bytes correct')) for (k,v,key),g in group(rows0,'method view policy').items()])
if __name__=='__main__':main()
