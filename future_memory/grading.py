"""Lock target map before model scores. No fuzzy or embedding grading."""
from lib9 import *
def norm(s):
    s=s.lower().replace('&',' and ').replace('%',' percent ').replace('’',"'").replace("'","").replace('.','')
    for j,x in enumerate('zero one two three four five six seven eight nine'.split()):
        s=re.sub(r'\b'+x+r'\b',str(j),s)
    s=re.sub(r'(\d)\s*(am|pm)\b',r'\1 \2',s)
    s=re.sub(r'(?<=\d)(st|th|nd|rd)\b','',s)
    return ' '.join(re.findall(r'[a-z0-9]+',s))
aliases={
 'd03n':'9:30','d03a':'9:30','d03b':'10:00 am',
 'd04n':'large pizza','d05n':'8:30 pm|8:30 standard|standard 8:30|8:30 standard showing',
 'd05a':'9:50 pm','d05b':'8:30 pm','d06n':'table for 3|party of 3','d07n':'table for 4|party of 4',
 'd07a':'table for 4|party of 4','d07b':'table for 5|party of 5',
 'd10n':'2%','d10a':'2%','d10b':'whole','d11a':'3pm','d11b':'5pm',
 'd13a':'chicken and bacon pizzas|chicken and bacon pizza','d13b':'pepperoni pizza','d14n':'6|6 pumps of vanilla syrup',
 'd15n':'AMC on Adams Street|AMC Adams Street|AMC theater on Adams','d15a':'Regal','d15b':'AMC on Adams|AMC theater on Adams Street',
 'd16b':'mushrooms','d16n':'extra cheese mushrooms|mushrooms and extra cheese','d17a':'plain','d18a':'black and white mocha seasonal offering',
 'd19a':'fog harbor','d20a':'25th','d20b':'1st','d21n':'oat','d21a':'almond','d21b':'soy',
 'd22n':'Lyft regular','d22b':'Lyft regular','d22a':'2 shared lyft','d23b':'Lyft regular','d23n':'Lyft regular'}
def keys():
    a={r['id']+'n':r['target'] for r in read('natural/native.json')}
    for r in read('natural/newkey.json'):
        for l,t in zip('ab',r['targets']):a[r['id']+l]=t
    for r in read('natural/pairs.json'):
        for l in 'ab':a[r['id']+l]=r['gold_'+l]
    rev={r['id']:r for r in read('natural/review.json')+read('natural/pair_review.json')}
    out={}
    for i,t in a.items():
        b=rev[i];strict={norm(u) for u in t.split('|')}
        accept=strict|{norm(b['target'])}|{norm(u) for u in aliases.get(i,'').split('|') if u}
        included=b['confidence']=='clear' and i!='d01n'
        if not included:accept=strict
        out[i]=dict(panel='pairs' if i[0]=='p' else dict(a='follow1',b='follow2',n='native')[i[-1]],include=int(included),
                    target=t,strict=sorted(strict),accept=sorted(accept),witness=b['witness'])
    return out
if __name__=='__main__':dump('natural/locked.json',keys())
