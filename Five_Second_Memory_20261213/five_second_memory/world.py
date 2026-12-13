"""Synthetic personal histories. Authority for labels stays on the evaluation side.

make(seed, family) returns (sessions, queries). Sessions contain five strings per
fact. A question is (text, stratum, alternative_paths, answer). An alternative
path is a list of exact propositions, each sufficient together and minimal.
Report dates on exact quotations are preserved when a quotation is repeated.
"""
from datetime import date, timedelta
import itertools
import random
import re

DEV = ('town','harbor')
FINAL = ('festival','campus')
FAMILIES = DEV+FINAL
NAMES = (
    'Vera Luca Dion Fiona Mira Saul Rohan Lina Neal Reese Dean Sadie Maia Xavi Cleo Idris',
    'Farah Jack Quinn Ruth Olive Theo Nia Perry Emil Kayla Hector Asha Ali Ben Rose Colin',
    'Iris Layla Tariq Evan Sven Maya Uma Karim Jasper Jade Leon Milo Ravi Nova Paolo Mabel',
    'Lars Anya Lola Finn Hugo Sofia Tessa Owen Rosa Omar Della Zara Hana Callum Sean Kira',
)
PLACES = (
    'Pine Cedar Oak Lake Rose Brook Birch Dusk Swan Fox Elm Hazel',
    'Tern Quay Salt Anchor Pier Pearl Coral Sail Tide Gale Drift Cove',
    'Copper Banner Rosewood Cider Sunbeam Sky Velvet Bronze Denim Indigo Maple River',
    'Delta North Summit Prism Bright West Olive Crown Quartz High Meadow Field',
)
# Include both repeated attributes and conflicting distractors on different people.
VALUES = {
    'avoids': 'walnuts,peanuts,fish,sesame,mustard,soy,milk,eggs,wheat,almonds,honey,celery',
    'hobby': 'knitting,sailing,origami,photography,gardening,singing,boxing,skating,weaving,cycling,drumming,painting',
    'pet': 'Comet,Pip,Lucky,Buddy,Poppy,Biscuit,Pixel,Pepper,Shadow,Bramble,Patch,Mocha',
    'transport': 'tram,bicycle,train,taxi,van,bus,scooter,ferry,subway,car',
    'brings': 'four bowls,six cups,two trays,nine jars,ten plates,three kettles,five baskets,eight mugs,seven spoons,eleven teapots',
}
# Public controlled language, unambiguous even with unseen entity names.
VERBS = {
    ('mentor','confirmed'):'named',
    ('partner','confirmed'):'chose',
    ('club','confirmed'):'joined the club',
    ('base','confirmed'):'was based at',
    ('avoids','confirmed'):'avoided eating',
    ('hobby','confirmed'):'enjoyed',
    ('pet','confirmed'):'had a pet named',
    ('visits','possible'):'was considering a visit to',
    ('visits','denied'):'ruled out a visit to',
    ('visits','confirmed'):'visited',
    ('brings','confirmed'):'brought',
    ('transport','confirmed'):'commuted by',
}
SUFFIX = {'mentor':' as a mentor', 'partner':' as a project partner'}
INVERSE = {v:k for k,v in VERBS.items()}
PATTERN = re.compile(r'On (\d{4}-\d\d-\d\d), ([A-Za-z]+) ('+'|'.join(map(re.escape,INVERSE))+r') ([A-Za-z]+(?: [A-Za-z]+)*)\.')
def render(fact):
    who,rel,obj,day,status=fact
    return f'On {day}, {who} {VERBS[rel,status]} {obj}{SUFFIX.get(rel,"")}.'
def parse(sentence):
    match=PATTERN.fullmatch(sentence)
    if match is None:
        raise ValueError('unrecognized assertion')
    day,who,action,obj=match.groups()
    rel,status=INVERSE[action]
    if rel in SUFFIX:
        if not obj.endswith(SUFFIX[rel]):raise ValueError('incomplete role')
        obj=obj[:-len(SUFFIX[rel])]
    return who,rel,obj,day,status

def _links(k,rng,n):
    # Directed role nominations. A partner selection need not be reciprocated.
    order=rng.sample(range(n),n)
    if k==0:  # two rings, opposite orientations and different step sizes
        indices=[((i+1)%n,(i-3)%n) for i in range(n)]
    elif k==1:  # two local circles with cross-community collaboration
        indices=[(5*(i//5)+(i+1)%5,(i+5)%n) for i in range(n)]
    elif k==2:  # concentrated mentoring by a few performers
        indices=[((i+1)%3 if i<3 else rng.randrange(3),3+(i+1-3)%7) for i in range(n)]
    else:  # a hierarchy, with cross-rank links
        indices=[((i-1)//2 if i else 1,(i+4)%n) for i in range(n)]
    # Remove a role collision, retaining the topology for all other subjects.
    links={}
    for i,(a,b) in enumerate(indices):
        if b in (a,i): b=rng.choice([j for j in range(n) if j not in (a,i)])
        links[order[i]]=(order[a],order[b])
    return links

def _stream(seed,family):
    k=FAMILIES.index(family)
    r=random.Random('history-v1/'+family+'/'+str(seed))
    people=r.sample(NAMES[k].split(),10)
    sites=[w+' '+r.choice(('Hall','House','Lodge','Park')) for w in PLACES[k].split()]
    clubs=[w+' '+r.choice(('Guild','Society','Circle')) for w in PLACES[k].split()]
    links=_links(k,r,len(people))
    dates=[]
    today=date(2024+k,1,2)+timedelta(days=r.randrange(175))
    for _ in range(12):
        today+=timedelta(days=r.randint(1,8))
        dates.append(today.isoformat())
    S=[[] for _ in dates]
    for i,p in enumerate(people):
        a,b=links[i]
        days=list(range(len(S)))
        r.shuffle(days)
        # Distribute the stable information across sessions without a role-specific clock.
        stable={'mentor':people[a],'partner':people[b],'club':r.choice(clubs)}
        stable.update({rel:r.choice(v.split(',')) for rel,v in VALUES.items()})
        for j,(rel,obj) in enumerate(stable.items()):
            u=days[j]
            S[u].append((p,rel,obj,dates[u],'confirmed'))
        moves=sorted(r.sample(range(len(S)),3))
        for u,base in zip(moves,r.sample(sites,3)):
            S[u].append((p,'base',base,dates[u],'confirmed'))
        for u,place,status in zip(r.sample(range(len(S)),3),r.sample(sites,3),('possible','confirmed','denied')):
            S[u].append((p,'visits',place,dates[u],status))
    # Independent, dated confirmations are valid alternatives. In addition,
    # quotation repetition exercises a lossless deduplicator.
    eligible=[(i,f) for i,s in enumerate(S[:-1]) for f in s if f[1] in ('mentor','partner','club','hobby','avoids','pet')]
    for i,f in r.sample(eligible,6):
        j=r.randrange(i+1,len(S))
        S[j].append((*f[:3],dates[j],f[4]))
    old=[(i,f) for i,s in enumerate(S[:-1]) for f in s]
    for i,f in r.sample(old,12):
        S[r.randrange(i+1,len(S))].append(f)
    for s in S:r.shuffle(s)
    return S

def _questions(seed,family,sessions):
    # Query choices are sampled independently after all observations exist.
    k=FAMILIES.index(family)
    r=random.Random('exam-v1/'+family+'/'+str(seed))
    idx={}
    for f in dict.fromkeys(itertools.chain.from_iterable(sessions)):
        p,rel,obj,day,status=f
        idx.setdefault((p,rel,status),[]).append(f)
    def get(p,rel,status='confirmed'):
        return idx[p,rel,status]
    people=sorted(set(key[0] for key in idx))
    r.shuffle(people)
    out=[]
    def ask(q,c,groups,answer):
        routes=[list(path) for path in itertools.product(*groups)]
        out.append((q,c,routes,answer))
    single=[
        ('club','confirmed','Which club did {} join?','Which association gained {} as a member?'),
        ('brings','confirmed','What did {} bring, including the quantity?','Which items arrived with {}, and how many?'),
        ('visits','denied','Where did {} rule out a visit?','Which destination did {} reject?'),
        ('visits','possible','Which place was {} considering for a visit?','Which stop was still tentative for {}?'),
        ('visits','confirmed','Which place did {} actually visit?','Where did {} make a confirmed trip?'),
        ('transport','confirmed','How did {} commute?','What form of transit did {} take to work?'),
    ]
    multi=[
        ('club','Which club did {} join?','Which association gained {} as a member?'),
        ('pet','What was the name of the pet of {}?','What did {} call their animal companion?'),
        ('transport','How did {} commute?','What form of transit did {} take to work?'),
        ('brings','What did {} bring, including the quantity?','Which items arrived with {}, and how many?'),
        ('visits','Which place did {} actually visit?','Where did {} make a confirmed trip?'),
    ]
    domain=[
        ('avoids','I am packing a picnic for {}. Which ingredient should I leave out?','Which food should I skip when making lunch for {}?'),
        ('hobby','I want to pick a gift for {}. What pastime could guide my choice?','Which leisure interest could inspire a birthday present for {}?'),
        ('pet','I am ordering a collar for the pet of {}. What name should I engrave?','Whose name belongs on an animal tag for {}?'),
        ('transport','I need to plan a backup ride for {}. What is their usual way to get to work?','Before arranging replacement travel for {}, which regular commuting mode matters?'),
    ]
    def bridge(root,hops):
        desc=root
        groups=[]
        who=root
        for _ in range(hops):
            choices=[rel for rel in ('mentor','partner') if get(who,rel)[0][2]!=root]
            role=r.choice(choices)
            g=get(who,role)
            groups.append(g)
            desc=(('the mentor named by ' if role=='mentor' else 'the project partner chosen by ')+desc if k<2
                  else ('the person named as mentor by ' if role=='mentor' else 'the person selected as teammate by ')+desc)
            who=g[0][2]
        return desc,who,groups
    def balanced(tasks):
        values=tasks*(len(people)//len(tasks))+r.sample(tasks,len(people)%len(tasks))
        r.shuffle(values)
        return values
    singles=balanced(single)
    multis=balanced(multi)
    opens=balanced(domain)
    temporal=balanced([0,1])
    depth=balanced([1,2])
    indirect=balanced([0,1,1])
    for i,p in enumerate(people):
        a,b,q0,q1=singles[i]
        target=get(p,a,b)
        ask((q0 if k<2 else q1).format(p),'one',[target],target[0][2])
        for kind,tasks,hops in [('multi',multis,depth[i]),('open',opens,indirect[i])]:
            title,who,groups=bridge(p,hops)
            rel,q0,q1=tasks[i]
            target=get(who,rel)
            ask((q0 if k<2 else q1).format(title),kind,groups+[target],target[0][2])
        title,who,groups=bridge(p,temporal[i])
        states=sorted(get(who,'base'),key=lambda f:f[3])
        a,b=sorted(r.sample(range(3),2))
        t,u=states[a],states[b]
        q=(f'Where was {title} based on {t[3]} and on {u[3]}, in that order?' if k<2
           else f'Which locations served as bases for {title} on {t[3]} and {u[3]}, respectively?')
        ask(q,'time',groups+[[t],[u]],t[2]+' then '+u[2])
    r.shuffle(out)
    return out

def make(seed:int,family:str):
    sessions=_stream(seed,family)
    return sessions,_questions(seed,family,sessions)

# Independently worded development stress test. The function accepts a
# question string alone and has no access to the stream or its graph.
_REWRITE = (
    ('Which club did {} join?', 'Which group did {} become part of?', 'To which social group did {} sign up?'),
    ('What did {} bring, including the quantity?', 'Which objects did {} carry along and how many?', 'What was the contribution of {}, including the count?'),
    ('Where did {} rule out a visit?', 'Which trip did {} exclude?', 'Which destination did {} take off the table?'),
    ('Which place was {} considering for a visit?', 'Which journey was {} contemplating?', 'Which destination was only under consideration by {}?'),
    ('Which place did {} actually visit?', 'Where did {} really go?', 'Which destination did {} reach in person?'),
    ('How did {} commute?', 'What means of travel did {} use for work?', 'How did {} make the daily journey to work?'),
    ('What was the name of the pet of {}?', 'What was the animal belonging to {} called?', 'By what name did the animal of {} go?'),
    ('I am packing a picnic for {}. Which ingredient should I leave out?', 'I will cook for {}. Which food should I omit?', 'What should I keep off the dinner menu for {}?'),
    ('I want to pick a gift for {}. What pastime could guide my choice?', 'For a holiday surprise for {}, which interest should I consider?', 'What activity would help me select a present for {}?'),
    ('I am ordering a collar for the pet of {}. What name should I engrave?', 'An animal belonging to {} needs an ID tag. What should I call it?', 'What should I write on a personalized animal bowl for {}?'),
    ('I need to plan a backup ride for {}. What is their usual way to get to work?', 'To replace a trip to work for {}, which means of travel should I account for?', 'I need an alternative route to work for {}. How do they normally travel?'),
)
def rephrase(q:str,seed:int):
    """Dev wording changes, with both possessive and nested role syntax."""
    r=random.Random('stress-v1/'+q+'/'+str(seed))
    def rewrite_slot(desc):
        roles=[]
        while desc.startswith('the '):
            if desc.startswith('the mentor named by '):
                desc=desc.removeprefix('the mentor named by ')
                roles.append(('mentor','adviser'))
            elif desc.startswith('the project partner chosen by '):
                desc=desc.removeprefix('the project partner chosen by ')
                roles.append(('project partner','project collaborator'))
            else:
                raise ValueError('development roles only')
        if not re.fullmatch('[A-Za-z]+',desc): raise ValueError('invalid anchor')
        possessive=r.choice((False,True))
        for role in reversed(roles):
            noun=r.choice(role)
            desc=(f"{desc}'s chosen {noun}" if possessive else f'the {noun} picked by {desc}')
        return desc
    for original,x,y in _REWRITE:
        prefix,suffix=original.split('{}')
        if q.startswith(prefix) and q.endswith(suffix):
            return r.choice((x,y)).format(rewrite_slot(q[len(prefix):-len(suffix)]))
    date_pair=re.fullmatch(r'Where was (.+) based on (\d{4}-\d\d-\d\d) and on (\d{4}-\d\d-\d\d), in that order\?',q)
    if date_pair:
        person,a,b=date_pair.groups()
        who=rewrite_slot(person)
        return r.choice((f'Give the two bases of {who} for {a} and {b}, earliest first.',
                         f'Comparing {a} with {b}, where was {who} stationed on each day?'))
    raise ValueError('unrecognized development question')
