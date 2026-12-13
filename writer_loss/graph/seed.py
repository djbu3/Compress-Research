"""Closed-world, graph-first dialogues. No corpus, models or benchmark imports."""
import argparse,datetime as dt,json,random,math,itertools
from pathlib import Path
from collections import Counter
BASE=Path(__file__).resolve().parent
KINDS=('date','quantity','relation','rare','negation','intent','correction','attribution')
# Recurrent project, donated item, optional activity.
PROGRAMS=[
"""chess club|chess sets|run a beginners' game
river clean-up|canvas bags|coordinate a clean-up
garden club|herb seedlings|design a vegetable plot
film society|movie posters|chair a discussion
reading circle|mystery novels|host a book swap
pottery group|clay bowls|demonstrate a glazing technique
running club|water bottles|lead a morning run
birding group|field guides|plan a dawn walk
quilting circle|fabric squares|make a wall hanging
youth orchestra|music stands|organize a recital
bike co-op|bike lights|help at a repair day
art collective|sketchbooks|teach a drawing class
history society|old maps|curate a local exhibit
theater company|costumes|work backstage
drama club|scripts|direct a play
community kitchen|soup bowls|plan a supper""",
"""animal shelter|pet blankets|foster a kitten
astronomy circle|star charts|lead a sky watch
choir|songbooks|arrange a duet
railway museum|train models|host a tour
dance troupe|scarves|design a routine
language exchange|dictionaries|lead a practice session
surf club|beach towels|organize a beach picnic
lending library|comic books|start a comics group
cooking class|wooden spoons|share a recipe
photo society|camera straps|curate a gallery
day camp|kites|coach a game
walking society|sun hats|host a social"""]
NAMES=['Tara Eli Finn Noor Mia Hugo Cora Theo Jules Mae Lena Sage Omar Ben Erin Zac Devon Cleo Kian Nina Chris Reva Nico Finnley Gus Emery Gwen Kit Max Jade Asha Luca Ana Cruz Ada Wayne Zion Iris Jeff June Maya Ella Felix Sid Ray Rowan Arlo Lucy Dani Ezra Neil Belle Oscar Ava Ian Summer Zoe Lia Luis Amy Leon Mara Mel Quinn Milo Sara Tim Avaia Cole Lila Sam Nori Nora'.split(),
       'Hana Kenji Pio Ravi Min Jae Mira Pietro Yun Luisana Cam Han Pierre Kim Lorena Akira Luka Marta Joelle Alma Diego Alba Axel Lola Bo Delia Uma Tao Eva Victor Sol Sasha Bella Kai Brooke Ace Hanae Paula Evaine Celine Frank Olive Jin Juno Paco Fleur Enzo Mila Lenae Hazel'.split()]
ROLES=['cousin','neighbor','friend','coworker','former roommate','classmate','teammate','mentor','aunt','uncle','sister','brother']
SHADES=['violet','teal','navy','coral','ochre','indigo','turquoise','lime','maroon','gold','emerald','silver','lavender','magenta']
ICONS=['fox','owl','peach','moth','pear','panda','rabbit','pineapple','comet','bee','maple leaf','turtle','sparrow','sailboat','sunflower']
TOWNS=['Ashford Brindle Alderport Hawfield Lakecrest Bayside Westbank Millgate Elmwood Fernbrook Pineview Cliffton'.split(),
       'Clearport Rosefield Sunford Greendale Plainview Gardenvale Crestford Wyndale Redcliff Birchport Brookton Eastshore'.split()]
PLACES=['park','plaza','town hall','arts center','library','coffee shop','school','market']
GREET=['Hey, got a minute?','How have you been?','Hi! Ready for a catch-up?','Hey, feels like ages!','Got time for a chat?','So nice to hear from you!']
OPEN=['Sure, what’s new?','Of course! Tell me everything.','Hey! What have you been up to?','Great to hear from you. What’s going on?','I was hoping we’d get to chat!']
SHIFT=['Oh, one more thing. ','Actually, ','By the way, ','Anyway, ','I nearly forgot! ','Oh, ','Also, ','In other news, ','','','','']
REACTIONS=['Thanks for the update.','Oh, really?','That’s interesting!','I see.','Nice to know.','Oh wow.','Good to hear.','That’s good to know.','I hear you.','Huh, interesting.','Tell me more!','I hadn’t heard about that.']
FOLLOW=['How did you get there?','What was the trip there like?','Was it far to travel?','Did you drive?','How’d you get over there?']
MOVES=['walked','took the bus','cycled','caught a train','took a taxi','drove','got a lift']
def fmt(day):return f"{day.day} {day.strftime('%B')}, {day.year}"
def item(r,program,who,helper,role,day,round_,kind,b):
    proj,objs,action=program
    date=day-dt.timedelta(days=r.randint(1,9))
    name=r.choice(TOWNS[b]);loc=name+' '+r.choice(PLACES);guest=r.choice(TOWNS[b]);n=r.randrange(3,46)
    shade=r.choice(SHADES);icon=r.choice(ICONS)
    prev,next_=r.sample(range(2,53),2)
    # Graph declarations precede both renderers. Each node carries an event scope.
    edge=dict(project=proj,actor=who,visit=fmt(date),location=loc,helper=helper,role=role,
              objects=objs,count=n,action=action,icon=icon,shade=shade,old=prev,correct=next_,
              guest=guest,transport=r.choice(MOVES),kind=kind,order=round_)
    return edge
def realize(g,style):
    # Emit pairs of observed wording and proposition. Only the selected properties are asserted.
    a=g['actor'];e=g['project'];d=g['visit'];loc=g['location'];o=g['objects'];n=g['count']
    h=g['helper'];r=g['role'];x=g['action'];s=g['shade'];m=g['icon'];f=g['old'];c=g['correct'];w=g['guest']
    k=g['kind'];t=g['transport'];foreign=style==2;article='an' if s[0] in 'aeiou' else 'a'
    d1=dt.datetime.strptime(d,'%d %B, %Y')
    day=f"{d1.strftime('%B')} {d1.day}, {d1.year}"
    if k=='date':
        text=[f"I went to the {e} meeting on {day}.",f"The {e} meeting I attended was on {d}.",f"Just checked my calendar. {day} was when I made it to the {e} meeting."][style]
        fact=f"{a} attended the {e} meeting on {day}."
    if k=='quantity':
        text=[f"I gave the {e} {n} {o}.",f"I donated {n} {o} to the {e} this time.",f"The {e} got {o} from me, {n} in all."][style]
        fact=f"{a} donated {n} {o} to the {e}."
    if k=='relation':
        text=[f"My {r} {h} came to the {e} with me.",f"I brought {h}, my {r}, along to the {e}.",f"You know {h}? We're related. {h} is my {r}." if r in ['aunt','uncle','cousin','brother','sister'] else f"{h} is my {r}."][style]
        if foreign:text+=f" We went to the {e} together."
        fact=f"{h} accompanied {a} to the {e}."
    if k=='rare':
        text=[f"The {e} gave me a badge with {article} {s} {m} on it.",f"I got a pin from the {e}. It shows {article} {s} {m}.",f"Guess what's on the badge they handed me at the {e}? {article.capitalize()} {s} {m}!"][style]
        fact=f"{a} received a badge with {article} {s} {m} from the {e}." if style!=1 else f"{a} received a pin with {article} {s} {m} from the {e}."
    if k=='negation':
        text=[f"I didn't sign up to {x} at the {e}.",f"I never signed up to {x} at the {e}, despite the rumor.",f"People keep saying I signed up to {x} for the {e}. I didn't."][style]
        fact=f"{a} did not sign up to {x} at the {e}."
    if k=='intent':
        text=[f"I might {x} for the {e}. I haven't decided.",f"I'm considering whether to {x} at the {e}. No promises yet!",f"The {e} asked if I'd {x}. Maybe, but I haven't made up my mind."][style]
        fact=f"{a} is considering whether to {x} for the {e} and is undecided."
    if k=='correction':
        text=[f"The {e} meeting is in room {c}, not room {f} as advertised.",f"Correction on the {e} meeting! The flyer says room {f} but it's actually room {c}.",f"Scratch that room number for the {e} meeting. They printed {f} by mistake. It's room {c}."][style]
        fact=f"The corrected room for the {e} meeting is {c}."
    if k=='attribution':
        text=[f"{h} told me the {e} may get a grant from {w}.",f"According to {h}, the {e} might get a grant from {w}.",f"I heard a rumor from {h} about a possible grant for the {e} from {w}."][style]
        fact=f"{h} reported a possible grant from {w} for the {e}."
    main=[(k,fact)]
    if k=='correction':main.append((k,f"The {e} meeting listing gave room {f} in error."))
    if k=='relation':main.append((k,f"{h} is {a}'s {r}."))
    # A dated visit independent of the cited meeting, volunteering or grant.
    if k=='date':
        sec=[f"It was at the {loc}.",f"That was at the {loc}.",f"We met over at the {loc}."][style]
        sf=f"The {e} meeting {a} attended was at the {loc}."
    else:
        sec=[f"I visited the {e} at the {loc} recently.",f"I stopped by the {e} at the {loc}.",f"That group had a table at the {loc} so I went over to see them."][style]
        sf=f"{a} saw members of the {e} at the {loc}."
    third=[f"I {t} there.",f"I {t}.",f"That time? I {t} to get there."][style]
    return (text,main),(sec,[('place',sf)]),(third,[('travel',f"{a} {t} to the {loc} for the {e}.")])
def hist(label,i,errors=None):
    b=int(label=='transfer')
    rng=random.Random((1337 if label=='seed' else 5238 if b else 3887)+i)
    # Same entities, dates, length, and innovations for adaptive vs control.
    people=rng.sample(NAMES[b],8);names=people[:2]
    day=dt.date(rng.randrange(2018,2025),rng.randrange(1,11),rng.randrange(11,25))
    program=[a.split('|') for a in rng.sample(PROGRAMS[b].splitlines(),6)]
    roles=[rng.choice(ROLES) for _ in program]
    # Sampling without replacement per project. Fix random draws by project and kind.
    routes=[]
    for j in range(6):
        order={k:-math.log(1-rng.random())/(.10+float((errors or {}).get(k,0))) for k in KINDS}
        routes.append(sorted(KINDS,key=order.get)[:3])
    rows=[];graphs=[]
    for epoch in range(3):
        day+=dt.timedelta(days=rng.randrange(13,22))
        sid=f"{label}-{i:03d}-{epoch+1}";turns=[];facts=[];nodes=[]
        row=dict(id=sid,session=epoch+1,date=('5:00 pm on '+fmt(day)),turns=turns,facts=facts)
        def say(x,body,obs=()):
            pos=len(turns)
            turns.append(dict(speaker=names[x],text=body))
            for k,t in obs:facts.append(dict(turn=pos,text=t,kind=k))
            return pos
        speaker=rng.randrange(2)
        say(speaker,rng.choice(GREET));say(1-speaker,rng.choice(OPEN))
        indexes=[rng.sample(range(z,6,2),3) for z in (0,1)]
        long=set(rng.sample(range(6),2))
        for j in range(6):
            x=(speaker+j)%2;p=indexes[x].pop()
            g=item(rng,program[p],names[x],people[2+p],roles[p],day,epoch+1,routes[p][epoch],b)
            style=2 if b else rng.randrange(2)
            (text,main),(sec,second),(third,extra)=realize(g,style)
            prefix=rng.choice(SHIFT) if j else ''
            if prefix.endswith(', ') and not text.startswith(('I ', "I'm",g['helper']+' ')):
                text=text[0].lower()+text[1:]
            pos=say(x,prefix+text,main)
            # Use an independent RNG to maintain counterfactual structure.
            alt=random.Random(19281*i+91*j+epoch)
            reaction=rng.choice(REACTIONS)
            if j not in long and alt.random()<.48:
                reaction=alt.choice(['Where was that meeting?','Where did the group meet?'] if g['kind']=='date' else ['Have you seen the group lately?','So where did you see them?','Have you been over there?'])
            say(1-x,reaction)
            if g['kind']!='date' and b:
                sec=alt.choice([sec,f"I caught up with the {g['project']} at the {g['location']}.",f"Last time I saw them, they were at the {g['location']}.",f"I went to see that group at the {g['location']}."])
            if g['kind']!='date' and not b:
                sec=alt.choice([sec,sec,f"I went to see them at the {g['location']}.",f"I saw the folks from the {g['project']} at the {g['location']}."])
            loc=say(x,sec,second)
            times=[pos,loc]
            if j in long:
                say(1-x,rng.choice(FOLLOW))
                times.append(say(x,third,extra))
            nodes.append(dict(slot=p,turns=times,edge=g))
        rows.append(row)
        reached=set(f['turn'] for f in facts)
        graphs.append(dict(id=sid,nodes=nodes,non_target=[j for j in range(len(turns)) if j not in reached]))
    return rows,graphs
def generate(label,n,errors=None):
    rows=[];events=[]
    for i in range(n):
        v,g=hist(label,i,errors);rows+=v;events+=g
    assert len({r['id'] for r in rows})==n*3
    for r in rows:
        assert len(r['turns'])==24 and len({t['speaker'] for t in r['turns']})==2
        assert all(t['speaker']!=u['speaker'] for t,u in zip(r['turns'],r['turns'][1:]))
        assert all(0<=f['turn']<24 and f['kind'] in KINDS+('place','travel') for f in r['facts'])
    for suffix,z in [('',rows),('_edges',events)]:
        (BASE/(label+suffix+'.json')).write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n')
    print(label,len(rows),len(rows)*24,dict(Counter(f['kind'] for r in rows for f in r['facts'])))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--adaptive',type=Path);a=p.parse_args()
    if a.adaptive:
        errors=json.loads(a.adaptive.read_text())
        assert all(0<=float(errors[k])<=1 for k in KINDS)
        generate('adaptive',18,errors)
    else:
        for mode,n in [('seed',36),('control',18),('transfer',18)]:generate(mode,n)
