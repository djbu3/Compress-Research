"""Fixed, independently authored questions. No model output used."""
import json
from pathlib import Path
from collections import Counter
h={d['id']:d['turns'] for d in json.loads(Path('histories.json').read_text())}
items=[]
def q(kind,question,value,paths,reason):
    hh=f't{1+len(items)//2:02d}'
    assert kind in ('fact','multi','temporal')
    assert value.lower() not in question.lower()
    for p in paths:
        assert all(0<=j<len(h[hh]) for j in p)
        assert p==sorted(set(p))
        assert any(value in h[hh][j] for j in p),(hh,value,p)
    items.append(dict(id=hh+'xy'[len(items)%2],history=hh,turn='User: '+question,kind=kind,target=value,new='',paths=paths,reason=reason))

q('fact','What airport did I want to fly into from LAX?','JFK',[[1]],'The initial request names the origin and destination.')
q('multi','How much was the fare I said I would take?','$861',[[8,9]],'The two fares differ by a dollar. The user takes the cheaper one.')
q('temporal','What was the latest return time you offered me from London?','12:15 p.m.',[[15]],'The London departures include two morning flights and one after noon.')
q('multi','Which city would I be leaving on the leg where I picked the 9:45 flight?','London',[[15,16]],'The user selects 9:45 from the London list.')
q('temporal','How many stops did I agree to in the end?','one',[[13,14]],'The operator discloses a stop and the user agrees despite the earlier preference.')
q('multi','How much extra was the flight I chose over the cheapest one?','$9',[[10,11]],'The 7:30 option costs extra and the user chooses it.')
q('temporal','Which city did I mention as my destination before I corrected myself?','Amsterdam',[[1]],'The user changes the destination to Paris in the same utterance.')
q('fact','Which airport did you suggest I fly out of?','LAX',[[2]],'The operator suggests the airport near the starting city.')
q('temporal','What return time did you offer after I asked about getting back earlier?','9:55 PM',[[17,18]],'The second time offered after the request is later rather than earlier.')
q('multi','I said I would be coming back on the 22nd. Which month was that?','May',[[5,6]],'The dates precede the month in a separate user turn.')
q('fact','Which cabin class did I say I preferred over first class?','business class',[[8]],'The user explicitly compares two cabin classes.')
q('multi','What day of the week was that 7:11 a.m. flight leaving?','Sunday',[[16,17,18]],'The date question and response refer to the preceding morning flight.')
q('fact','What was the most I could spend per night in my original request?','$200',[[8]],'The customer gave a hard per-night maximum.')
q('multi','What was the name of the hotel you quoted at $145 a night?','Best Western Plus Mill Creek Inn',[[11,13]],'The booking offer names the hotel. The later quotation refers to this hotel.')
q('fact','What was I going to Madison for?','a big convention',[[1]],'The traveler gives the purpose of the trip in Madison.')
q('temporal','What amenity did I say I did not care about just before asking about the bar?','breakfast',[[9,10]],'The traveler dismisses breakfast and then asks for a bar.')
q('multi','What was the nightly cost of the place I picked?','$149',[[10,11],[10,12]],'The list prices all three. Third place or the named booking identifies the CCO hotel.')
q('temporal','Which hotel did you mention immediately before the one I chose?','Royal Sun',[[10,11],[10,12]],'The choice resolves to the third listing and the preceding hotel is second.')
q('multi','How much was the place with the airport shuttle per night?','$149',[[14,16]],'The description identifies Staybridge. The following price reply refers to that hotel.')
q('fact','What star rating did you give the Holiday Inn Express?','4.5',[[18]],'The rating and hotel occur together.')
q('temporal','What was my original nightly limit before I raised it?','$150',[[5],[8,9]],'The first ceiling is stated and the operator repeats it before the traveler raises the cap.')
q('multi','What did the place I asked you to book cost per night?','$278',[[14,15]],'The traveler chooses the first hotel despite the price exceeding the revised maximum.')
q('fact','What was the name of that hotel in Park City?',"Marriott's Summit Watch",[[2]],'The user names the property and city.')
q('temporal','After you confirmed the cheapest rate, how much was the next one up?','$599',[[18,19]],'The second rate follows confirmation of the cheapest price.')
q('multi','Who performed my favorite of the three tracks?','Spyro Gyra',[[11,13]],'The user picks the last track just played. The song introduction names the performer.')
q('temporal','Which track did you suggest right after I asked for traditional jazz?',"Don't Blame Me",[[7,8]],'The request is followed by the Thelonious Monk suggestion.')
q('fact','When you first asked who I liked, whose name did I give you?','Sara Bareilles',[[2,3]],'An explicit first preference follows the request for a favorite artist.')
q('multi','Which song were we listening to when I compared the singer to Norah Jones?','Over and Over',[[20,21]],'The comparison follows a newly introduced Yamagata song.')
q('multi','Which song did I end up preferring out of the two?','No Role Modelz',[[9,17]],'The user prefers the J Cole song, whose title was given earlier.')
q('fact','Who did I want the new artist to sound like?','Eminem',[[3]],'The user supplies an artist to anchor recommendations.')
q('multi','What time were they due to play the team they had just beaten 16-4?','5:05 p.m.',[[4,8]],'The earlier result and upcoming fixture both identify Arizona.')
q('temporal','Who did Chicago beat last Saturday?','Milwaukee Brewers',[[6]],'The operator explicitly dates the Brewers game to last Saturday.')
q('multi','On what date did the Royals lose to the team you said was leading the National League West?','July 9th',[[10,12]],'The standings identify the Dodgers and the loss to them has a date.')
q('temporal','Who were the Royals scheduled to play on July 15th?','Texas Rangers',[[8]],'The planned opponent differs from the team in the previous game.')
q('temporal','What was the corrected score for the Mets in their last game?','4-5',[[7,8]],'The initial report associates a score with the last game and the operator immediately corrects it.')
q('fact','Who did you name as the main catcher for the Mets?',"Travis d'Arnaud",[[10]],'The operator explicitly states the main catcher.')
assert len(items)==36
out=Path('test.json')
s=json.dumps(items,ensure_ascii=False,indent=2)+'\n'
if out.exists():assert s==out.read_text()
else:out.write_text(s)
print(Counter(x['kind'] for x in items))
