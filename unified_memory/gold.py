"""Held-out evaluator only. No dependency on model outputs or architecture."""
from pathlib import Path
import json, re, unicodedata
from collections import Counter

def norm(s):
    """Preserve complete value strings and decimal/clock boundaries."""
    if s is None: return ''
    x = ''.join(c for c in unicodedata.normalize('NFKD', str(s).casefold())
                if not unicodedata.combining(c))
    x = x.replace('’',"'").replace("'","").replace('&',' and ')
    x = re.sub(r'(?<=\d)\s*([ap])\.?\s*m\b\.?',r' \1m',x)
    x = re.sub(r'\b0?(\d{1,2}):00(?=\s*(?:am|pm)\b)',r'\1',x)
    x = re.sub(r'\b0([1-9]):',r'\1:',x)
    x = re.sub(r'(?<=\d)(?:st|nd|rd|th)\b','',x)
    x = re.sub(r'(?<=\d)\.00\b','',x)
    x = re.sub(r'(?<=\d)\s*(?:(?:us )?dollars?|usd)\b','',x)
    for j,w in enumerate('zero one two three four five six seven eight nine ten'.split()):
        x = re.sub(r'\b'+w+r'\b', str(j), x)
    return ' '.join(re.findall(r'\d+(?:[.:]\d+)*|[a-z]+', x))

def accept(pred, aliases):
    """No substring, containment or fuzzy matching. An absent value cannot earn credit."""
    s=norm(pred)
    return bool(s) and any(s==norm(a) for a in aliases)

# Explicit alternatives defined from the transcript, cue and second interpretation.
# Bars separate equivalent complete values. Unit abbreviations are item-specific.
OLD={
 'n01':'delivered|getting delivery|pizza delivery|delivery within 30 minutes',
 'n02':'delivered|pizza delivery|delivery in 40 minutes',
 'n03':'5:30|17:30', 'n04':'Lyft regular|regular|standard Lyft',
 'n05':'immediate|immediately|right now|immediate pickup|pickup now|in 3 minutes|in 3 mins|3 minutes|3 mins',
 'n06':'buffalo chicken topping','n07':'wheatgrass',
 'n08':'2 people|party of 2|table for 2|2 guests',
 'n09':'bar seating|at the bar|the bar|seating at the bar',
 'n10':'6:10|18:10', 'n12':'Uber X|UberX|regular Uber|regular Uber X|regular UberX',
 'n13':'latte|caffe latte', 'n14':'soy','n15':'9:00|21:00',
 'n16':'7:00|19:00', 'n17':'bell peppers', 'n18':'barbecue sauce|BBQ|barbeque sauce',
 'n19':'6:30|18:30', 'n20':'Uber X', 'n21':'UberBlack|Black',
 'n23':'Tue|Tues','n24':'2 tickets',
 't01x':'John F Kennedy|John F Kennedy International Airport|JFK airport',
 't02x':'12:15', 't03x':'1 stop', 't03y':'$9 more|$9 extra',
 't04y':'Los Angeles International Airport|LAX airport',
 't05x':'9:55|21:55','t06x':'business','t06y':'Sun|Sunday August 20th',
 't07x':'$200 a night|$200 per night|$200/night',
 't08x':'convention|big convention|a convention','t08y':'free breakfast|the breakfast',
 't09x':'$149 a night|$149 per night|$149/night',
 't10x':'$149 a night|$149 per night|$149/night', 't10y':'4.5 stars|4.5 star|4.5 star rating',
 't11x':'$150 a night|$150 per night|$150/night',
 't11y':'$278 a night|$278 per night|$278/night',
 't12y':'$599 a night|$599 per night|$599/night',
 't14y':'Over and Over by Rachael Yamagata','t15x':'No Role Modelz by J Cole|No Role Modelz J Cole',
 't16x':'5:05|17:05','t16y':'Brewers|the Milwaukee Brewers','t17x':'July 9|9 July|Jul 9',
 't17y':'Rangers|the Texas Rangers', 't18x':'4 to 5|4:5',
 'a01':'vanilla bean creme frappuchino|vanilla bean creme frappuccino|vanilla bean',
 'a02':'thin crust','a04':'butter crust','a05':'mocha frappe|mocha frappuccino',
 'a06':'onion and mushroom|mushrooms and onion|mushroom and onions|mushrooms and onions|onions and mushrooms|onion and mushrooms|mushroom onion',
 'a07':'7:45 pm|19:45','a08':'med|medium sauce|medium wings',
 'a10':'ice green tropical tea|iced green tropical tea|iced tropical green tea|small ice green tropical tea|small ice tropical green tea',
 'a11':'jalapenos|jalapeno pepper','a13':'Juniper Frappuccino|tall Juniper Frappuccino',
 'a15':'7:45|19:45'}
NEW={
 'n01':'pick up|pick it up|picking it up|pick-up', 'n02':'pick up|pick it up',
 'n03':'4:30|16:30', 'n04':'Lyft XL|LyftXL',
 'n05':'9:00|9 PM|9 PM tonight|tonight at 9 PM|tonight 9 PM|tonight 9:00|9:00 tonight|21:00',
 'n07':'brussel sprouts','n08':'4 people|table for 4|party of 4|4 guests',
 'n09':'a table|table seating|at a table','n10':'9:20 pm|21:20',
 'n13':'cold brew coffee|a cold brew', 'n14':'nonfat|non fat milk|non fat|skim milk',
 'n15':'8:30|20:30','n16':'6:30|18:30','n19':'7:30|19:30',
 'n20':'Uber Pool', 'n21':'Select XL|Uber Select XL|UberSelectXL|Uber SelectXL',
 'n23':'Mon','n24':'3 tickets',
 'a02':'stuffed crust','a04':'parmesan crust','a05':'caramel frappe',
 'a06':'garlic and spinach|spinach garlic','a07':'7:50 PM|19:50',
 'a08':'mild sauce','a10':'cold brew coffee|a cold brew','a11':'roasted red peppers',
 'a13':'Matcha Frappuccino','a15':'8:15|20:15'}

def choices(i,x,table):
    return list(dict.fromkeys(v for v in [x]+table.get(i,table.get(i[:3],'')).split('|') if v))

def load(p):return json.loads(Path(p).read_text())
def build():
    labels=load('data/reference.json')
    reviews={r['id']:r for d in ('native','transfer','ambiguity') for r in load('data/'+d+'_review.json')}
    histories={h['id']:h['turns'] for d in ('native','transfer','ambiguity') for h in load('data/'+d+'/histories.json')}
    assert len(labels)==len(reviews)==92 and labels.keys()==reviews.keys()
    out={}
    for i,z in labels.items():
        b=reviews[i];mode={'ambiguous':'ASK','revision':'EDIT','resolved':'EDIT'}.get(z['kind'],'READ')
        j=i[:3]+'y' if mode=='ASK' else i
        clear=labels[j];ref=reviews[j]
        assert (z['target'],z['new'])==(clear['target'],clear['new'])
        ta=choices(j,z['target'],OLD);repl=choices(j,z['new'],NEW)
        agree=(mode==b['mode'] and accept(ref['target'],ta)
               and (mode=='READ' or accept(b['new'],repl)))
        # Use the incoming message as given. Reject confirming questions without assent.
        paths=clear['paths']
        if j=='n14x':paths=[[8],[11,12],[13]]
        if j=='t11x':paths=[[5]]
        if j=='a06y':paths=[[4,9],[2,4,6]]
        if j=='a14y':paths=[[8,10],[2,10,11]]
        for p in paths:
            assert p and p==sorted(set(p)) and min(p)>=0 and max(p)<len(histories[z['history']])
            assert not any(set(r)<set(p) for r in paths)
        out[i]=dict(target=z['target'],new=z['new'],kind=z['kind'],mode=mode,history=z['history'],
                    targets=ta,replacements=repl,paths=paths,agreed=int(agree),
                    path_agreed=int(any(x in ref['paths'] for x in clear['paths'])),
                    original_paths=z['paths'],review_paths=ref['paths'])
    return out
if __name__=='__main__':
    g=build()
    assert not accept('45',['4-5']) and not accept('4.5',['4-5'])
    assert accept('9:00 p.m.',['9 PM']) and accept('3 people',['three people'])
    assert not accept('4:30 am',['4:30 pm']) and not accept('UberXL',['UberX'])
    assert not accept('two or four',['four']) and not accept('', [''])
    print('items, value agreed, original path overlap by mode')
    for m in ('EDIT','READ','ASK'):
        a=[r for r in g.values() if r['mode']==m]
        print(m,len(a),sum(x['agreed'] for x in a),sum(x['path_agreed'] for x in a))
    print('disagreements',[(i,r['agreed'],r['path_agreed']) for i,r in g.items() if not min(r['agreed'],r['path_agreed'])])
    print('adjudicated routes',sum(len(r['paths']) for r in g.values() if r['mode']!='ASK'))
    f=Path('data/gold.json');s=json.dumps(g,ensure_ascii=False,indent=2)+'\n'
    if f.exists():assert f.read_text()==s
    else:f.write_text(s)
