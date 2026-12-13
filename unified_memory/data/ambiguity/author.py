"""Write fixed paired utterances. The pairs are counterfactual alternatives, never consecutive turns."""
from build import fixed
import json
Q=[]
def add(target,other,new,short,specific,reply,paths,reason):
    h='a%02d'%(len(Q)//2+1)
    for c,k,u,r in [('x','ambiguous',short,'User: '+reply),('y','resolved',specific,'')]:
        Q.append(dict(id=h+c,history=h,turn='User: '+u,kind=k,target=target,new=new,other=other,clarify=r,paths=paths,reason=reason))
add('vanilla bean creme','cinnamon shortbread','mocha',
    'Wait, change the flavor of that venti frappuchino to mocha.',
    'Wait, change the flavor of that venti frappuchino with nonfat creme to mocha.',
    'The one with nonfat creme.',[[21],[4,6,17],[4,6,16]],
    'Both blended drinks were upsized. Nonfat creme distinguishes the vanilla drink.')
add('thin','pan','stuffed',
    'Before we settle pickup, could you switch the crust on one of those medium pizzas to stuffed?',
    'Before we settle pickup, could you switch the crust on the medium pizza with black olives to stuffed?',
    'I meant the one with black olives.',[[19],[10,12,13,14],[11,12,13,14]],
    'Both were medium and had traditional sauce. Black olives belonged on the thin crust.')
add('$22','$26','$24',
    'I just checked online. Please correct one of those two ticket totals to $24 in my notes.',
    'I just checked online. Please correct the ticket total for the later screening to $24 in my notes.',
    'The figure you gave me for the later screening.',[[13,15]],
    'The 8 pm showing at NCG is later than the 7:40 IMAX showing. The two prices were quoted separately from the two times.')
add('butter','cajun','parmesan',
    "Hang on, change the crust flavor on that large pizza to parmesan.",
    "Hang on, change the crust flavor on that large pizza for the kids to parmesan.",
    "It's the one for the kids.",[[1,7],[1,5],[1,10],[7,9,10]],
    'Both pizzas are large. The children get pepperoni with plain butter after garlic was explicitly rejected.')
add('mocha','cinnamon short-bread','caramel',
    'Sorry, one of those grande frappes needs to be a different flavor. Switch it to caramel, please.',
    "Sorry, my friend's grande frappe needs to be a different flavor. Switch it to caramel, please.",
    "My friend's drink, please.",[[10,12]],
    'The two drinks share the same size. The friend asked for the mocha.')
add('mushroom and onion','Canadian bacon and tomato','spinach and garlic',
    'Can we change the toppings on one of the pan pizzas to spinach and garlic?',
    'Can we change the toppings on the pan pizza that was supposed to have anchovies to spinach and garlic?',
    'The pizza that was supposed to have anchovies.',[[2,4,5,6],[4,9]],
    'Anchovies were unavailable. The revised first topping pair was mushroom and onion.')
add('7:45','7:15','7:50',
    'The restaurant just called me back. Please correct one of the patio times to 7:50 before I decide.',
    'The restaurant just called me back. Please correct the later patio time to 7:50 before I decide.',
    'I meant the later slot.',[[17]],
    'Both patio times fit the party and date. The later one was 7:45.')
add('medium','hot','mild',
    "Actually, let's change the sauce on one of those ten-piece orders to mild.",
    "Actually, let's change the sauce on the less spicy of those ten-piece orders to mild.",
    'The less spicy batch.',[[6],[15]],
    'Both sets of wings are unbattered ten-piece orders. Medium is the milder requested sauce. Mild was offered, not ordered.')
add('extra sauce','extra sausage','extra mozzarella',
    'Could you swap that extra on one of the thin crusts for extra mozzarella?',
    'Could you swap that extra on the cheese thin crust for extra mozzarella?',
    'On the cheese one.',[[6,8],[8,15]],
    'Both pizzas have an extra. Cheese gets extra sauce and meat lovers gets extra sausage.')
add('ice tropical green tea','Golden Caffe Latte','cold brew',
    'Oops, one of those small drinks should be a cold brew instead.',
    'Oops, the small drink I asked for without sugar or extras should be a cold brew instead.',
    'The one I asked for without sugar or extras.',[[13]],
    'The tea had an explicit no-sugar, no-extras request. The latte had milk and extras.')
add('jalapeno','banana pepper','roasted red pepper',
    'One correction. Replace the pepper that goes with the pepperoni with roasted red pepper.',
    'One correction. Replace the pepper that goes with the pepperoni on the half-and-half pizza with roasted red pepper.',
    'On the half-and-half pizza.',[[2],[15]],
    'Two different peppers accompany pepperoni. Only the divided pizza uses jalapeno.')
add("Susan's Asian Cuisine","Chan's Buffet",'Dragon Garden',
    'My sister sent a recommendation. Swap one of those Asian restaurants on my shortlist for Dragon Garden.',
    'My sister sent a recommendation. Swap the Asian-American restaurant on my shortlist for Dragon Garden.',
    'The one that does a mix of Asian and American food.',[[13]],
    'Both restaurants meet the new Asian food requirement. Only Susan’s serves mixed Asian-American food.')
add('Juniper','Java Chip','Matcha',
    'Wait, I need to switch one of the tall flavors to Matcha. Still want the extra ice.',
    'Wait, I need to switch the tall flavor you read out first in that last recap to Matcha. Still want the extra ice.',
    'The flavor you read out first in that last recap.',[[17]],
    'The order of the drinks changed between readbacks. The final one names Juniper before Java Chip.')
add('pepperoni','italian sausage','chicken',
    'Change the meat on that medium pizza to chicken, will you?',
    'Change the meat on that medium pizza we took the Canadian bacon off to chicken, will you?',
    'The one we took the Canadian bacon off.',[[8,10],[10,11]],
    'The remaining meat on the second pizza is pepperoni. Both pizzas have meat.')
add('7:45p.m','10:20p.m','8:15 pm',
    "A friend just sent me a correction. Update one of tonight's listed times to 8:15 pm.",
    "A friend just sent me a correction. Update the earlier of tonight's listed times to 8:15 pm.",
    'The earlier screening.',[[9]],
    'The listed times are 7:45 and 10:20. No showing has been selected yet.')
add('pepperoni','mushrooms','black olives',
    'On that sheet pizza, swap the topping besides the sauce and cheese for black olives.',
    'On the second sheet pizza, swap the topping besides the sauce and cheese for black olives.',
    'I mean the second pizza.',[[15],[11,12,13,14]],
    'The onions were unavailable. Both pizzas have marinara and extra mozzarella, leaving pepperoni as the distinctive topping of the second.')
fixed('test.json',json.dumps(Q,ensure_ascii=False,indent=2)+'\n')
