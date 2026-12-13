"""First testable assertion per anonymous sampled line, with reviewed source passages."""
from pathlib import Path
import json
from collections import Counter
here=Path(__file__).resolve().parent
def save(c,rows):
    info=json.loads((here/f'retention-{c}.json').read_text())
    info['claims']={f'q{i:02}':row.split('|') for i,row in enumerate(rows.strip().splitlines(),1)}
    label=here.parent/'labels'/f'conv-{c}.json'
    assert set(info['claims'])==set(json.loads(label.read_text())['claims'])
    label.write_text(json.dumps(info,indent=1,ensure_ascii=False))
    print(label.name,Counter(q[0] for q in info['claims'].values()))
save(42,"""
S|On November 9 Joanna advised Nate to watch others' videos first to learn what his audience likes.|D28:16,D28:17,D28:18,D28:19|none, stated advice which Nate acknowledges.
S|On January 21 Nate expressed interest in watching the romantic drama recommended by Joanna.|D1:16,D1:17,D1:21|none, he says he will check it out.
N|On February 7 Nate planned to try new dairy-free flavors and toppings including chocolate and mixed berry.|D3:4,D3:7,D3:8,D3:9,D3:10,D3:12|modality, he wants to try new flavors and toppings. These specific flavors are stated preferences. A past cake also used chocolate and berries.
S|On January 23 Joanna said writing and spending time with friends bring her joy.|D2:24,D2:25,D2:27|none, direct reply naming both.
S|On July 10 Joanna reported finding a book from the 1900s with sketches and stories about Woodhaven.|D17:4,D17:5,D17:6,D17:8|none, names the town and describes the book in that exchange.
S|On January 21 Nate described the game as a team shooter.|D1:4,D1:5,D1:7|none, direct description.
S|On January 23 Joanna reported finishing and printing her first full screenplay.|D2:3|none, describes finishing and printing it last Friday.
S|On June 5 Joanna described a family photo on her cork board that reminded her daily of her family's love and encouragement.|D15:9,D15:10,D15:11|none, Nate asks and she explains.
S|On February 25 Nate reacted enthusiastically to Joanna's story.|D4:13,D4:14,D4:15|none, he says it sounds awesome.
S|On May 12 Nate proposed going hiking with Joanna and agreed to join her.|D11:15,D11:16,D11:17,D11:18|none, Nate both initiates the idea and accepts the subsequent invitation.
S|On November 4 Joanna reported arranging meetings with movie producers.|D26:1,D26:2,D26:3|none, stated directly.
N|On January 18 Nate reported winning his first CS:GO tournament.|D1:1,D1:3,D1:5,D1:7|time, the first conversation is January 21. He reports a win last week and gives no January 18 date.
S|On November 7 Nate reported having a blast while preparing for further tournaments.|D27:3|none, stated directly.
S|On January 23 Joanna said writing and spending time with friends bring her joy.|D2:24,D2:25,D2:27|none, both explicitly given as sources of joy.
S|On March 24 Nate was in an intense video game tournament.|D6:7|none, direct report of ongoing participation.
S|On May 12 Nate noted that hiking inspires Joanna creatively.|D11:11,D11:12,D11:13,D11:14,D11:15|none, he refers to inspiration and creative juices as she discusses hiking and writing.
S|On October 25 Nate said he was bored that day and took his turtles for a walk.|D25:15|none, explicit first-person account.
S|On January 23 Nate described starting to hang out with people beyond his usual tournament circle.|D2:16,D2:17,D2:18|none, states this in the context of meeting other competitors.
S|On November 4 Joanna agreed her meetings were exciting and meaningful.|D26:1,D26:3,D26:14,D26:15|none, she calls these meetings validating and exciting and links them to making a difference.
""")
save(43,"""
S|On December 16 John reported jogging without pain at the gym last Friday.|D24:14,D24:15,D24:16|none, specifies place, timing and absence of pain.
S|On December 11 Tim reacted with amazement to the atmosphere John described.|D23:5,D23:6|none, Tim says it sounds incredible before asking a question.
S|On June 15 John promised to update Tim on the brands he chooses.|D2:4,D2:5,D2:6|none, explicit promise.
S|On December 1 Tim asked how yoga was going for John and whether he had noticed improvements.|D20:2,D20:3,D20:4|none, the record reports the act of asking, which occurred.
N|John joined the Minnesota Wolves as shooting guard on May 21, 2023.|D1:3,D1:5,D1:7|time, the event date is given as exact in the sentence. John only reported having just signed on that date.
S|On November 11 John described a road trip with his wife along the European coastline.|D17:1,D17:2,D17:3|none, recounts the trip and their bonding in the past tense.
S|On June 15 John confirmed he had played in the recent game.|D2:14,D2:15,D2:16|none, direct answer.
S|On November 16 Tim reported visiting a UK castle on a trip.|D18:1|none, says he went last Friday.
S|On November 16 John described visualizing goals and success for motivation while studying.|D18:6|none, direct statement.
S|On August 2 John recalled Tim telling him about Harry Potter.|D4:8,D1:2,D1:18|none, explicit recollection and earlier discussions.
S|On May 21 Tim offered to give John tips for visiting Harry Potter locations if needed.|D1:18,D1:19,D1:20|none, explicit offer.
S|On June 15 John was exploring possible endorsements with Nike and Under Armour.|D2:2,D2:3,D2:4|none, both are under consideration.
S|On September 21 John reported planning a team trip to a new city next month, destination undecided.|D11:7,D11:8,D11:9|none, he specifies timing and asks for suggestions.
S|On October 17 John reported offering players advice and support on and off the court.|D14:7,D14:9|none, he describes mentoring younger players and trying to advise and support them in both settings.
S|On August 21 John described training at his new gym as great despite difficulty adapting his routine.|D8:1,D8:2,D8:3|none, states both reactions.
S|On December 1 Tim considered the yoga pose difficult.|D20:8,D20:9|none, direct reaction before the question.
S|On November 16 John wished Tim well on his exams during preparation.|D18:6,D18:8|none, directly stated in an exchange on studying.
S|On November 16 Tim reported visiting a UK castle last Friday and being impressed by the history and architecture.|D18:1|none, location, relative date and both features explicit.
""")
save(44,"""
S|On June 2 Audrey described feeling peace and gratitude in nature.|D7:1,D7:3,D7:7|none, mentions peace at the park and gratitude during the discussion of her hike.
S|On April 2 Audrey reported adopting a puppy named Pixie.|D2:1,D2:5|none, reports household adoption and puppy's name.
S|On September 6 Andrew found it heartwarming seeing the dogs enjoy themselves.|D18:7,D18:8,D18:9|none, direct response to the playdate photo.
S|On June 26 Audrey was unpacking boxes after moving.|D9:16,D9:17|none, explicitly describes this.
U|On September 24 Andrew shared a photo of flowers in his garden.|D19:15,D19:16,D19:17,D19:18|other, he shows flowers he has been caring for. Audrey says she has a garden as well, but whether the flowers are in his garden and in a photograph is unclear.
S|On November 22 Audrey reported taking her dogs to the pet salon.|D28:1,D28:3|none, she reports the visit last Friday.
S|On May 3 Audrey described a dog park near their usual walking park with trees and benches for observation.|D4:25,D4:26,D4:27|none, gives the location and both amenities.
S|On March 27 Andrew reported starting a job as a financial analyst.|D1:2|none, he reports the start last week.
N|On April 16 Audrey reaffirmed her enthusiasm for hiking with her dogs.|D2:19,D2:21,D3:1,D3:2,D3:6,D3:20,D3:22|time, on April 16 Andrew misses hiking and Audrey describes walking them in the park and bringing them to a pastry party. Audrey expressed enthusiasm for hiking with them on April 2.
S|On July 11 Andrew expressed willingness to talk later.|D12:16,D12:17|none, he proposes talking later.
S|On October 1 Audrey described nature as relaxing and clearing her mind.|D20:4|none, she describes relaxing in nature and clearing her mind on walks in the park.
S|On August 19 Audrey offered more guidance if Andrew tries grooming Toby.|D16:8,D16:9,D16:10|none, explicit conditional offer following his mention of Toby.
S|On October 28 Andrew praised Audrey's dedication to her dogs' health and happiness.|D26:7,D26:8,D26:9,D26:10|none, he praises her directly in response to her account of her efforts.
S|On April 2 Andrew fondly recalled hiking with his family's dog.|D2:16,D2:18,D2:20|none, explicitly misses those peaceful experiences.
S|On October 28 Audrey thanked Andrew for his support.|D26:8,D26:9|none, expresses gratitude for his encouragement.
U|Andrew shared a picture of the view from the top of the rock climb on June 13.|D8:1,D8:2,D8:3,D8:4|time, June 13 is the date of sharing, and the climb happened last Sunday. The repeated date in the record can modify either act.
S|On October 28 Audrey expressed excitement about the hike with her dogs and anticipated a peaceful day.|D26:19,D26:21,D26:23,D26:25,D26:27|none, expresses both expectations.
S|On April 2 Audrey and Andrew discussed dog-friendly places.|D2:8,D2:9,D2:10|none, Andrew asks for advice and Audrey discusses her search.
""")
