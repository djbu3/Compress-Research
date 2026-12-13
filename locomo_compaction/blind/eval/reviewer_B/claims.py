"""Record the first independently testable claim per line. Retention must already be frozen."""
import json
from pathlib import Path
from collections import Counter
out=Path(__file__).parent
base=out.parent
S,N,U,X='SNUX'
c47=[
(S, "John started playing chess to get better at strategy.", "D17:1,D17:7,D17:9", "none, John gives this motivation explicitly."),
(S, "James started learning a musical instrument a few days earlier.", "D3:2,D3:3,D3:5,D3:6", "none, James describes learning an instrument and dates the start relative to the 27 March conversation."),
(S, "James made a strategy game inspired by Civilization and Total War.", "D22:1,D22:4,D22:5", "none, James describes the completed game and both inspirations."),
(S, "John offered James support.", "D27:11,D27:12", "none, John offers to help with anything James needs."),
(S, "James was interested in learning about chess openings.", "D30:10,D30:11", "none, he explicitly welcomes resources on openings."),
(S, "John's parents started learning to code from him.", "D23:2", "none, John says this directly."),
(S, "James joined a new gaming platform.", "D2:1,D2:3", "none, James says he joined and describes the gaming community."),
(X, "", "", "none, the record is only a question."),
(S, "John was playing a new RPG with a futuristic dystopian story and immersive world.", "D5:4,D5:6,D5:8", "none, John describes feeling transported into a dystopia and praises the immersive gameplay."),
(S, "John said work commitments contributed to little progress in gaming.", "D5:2", "none, John cites work among the things keeping him busy."),
(S, "John won the regional chess tournament against intense competition.", "D30:2,D30:4,D30:6", "none, John reports a win in an intense event. The leading date marks the report."),
(S, "James has experience with programming.", "D1:6,D1:8", "none, James names languages and projects he worked on."),
(N, "James and John met in March 2022.", "D1:1,D17:13,D17:14,D17:15,D17:16", "time, the opening of a recorded conversation is not their first meeting. Both recall being classmates and skateboarding together at age ten."),
(S, "John attended a gaming convention.", "D3:9", "none, he recounts attending and taking a picture."),
(S, "John collaborated with a game developer on an online board game.", "D31:2,D31:3,D31:4", "none, he describes the collaboration and names the type of game."),
(S, "John appreciated James's advice on improving his chess strategy.", "D17:9,D17:10,D17:11", "none, he thanks James for the advice on openings, strategy and reviewing games."),
(S, "James responded positively to John's volunteer work.", "D11:1,D11:2,D11:4", "none, James praises his use of programming to help a foundation."),
(S, "James believes Manchester City are in bad form.", "D13:15,D13:16", "none, he says this directly in response to a City fan."),
]
c48=[
(S, "Deborah has a pendant that reminds her of her mother.", "D1:8,D1:9", "none, Deborah explicitly identifies her own pendant."),
(S, "Jolene acknowledged Deborah's support as meaningful and motivating.", "D25:8,D25:9,D4:10,D4:11", "none, she values the support and will keep going. She also explicitly calls the encouragement motivating."),
(S, "Jolene showed sketches of her ideas in the planner.", "D5:7,D5:9,D5:13", "none, she presents planner sketches while discussing her proposal."),
(S, "Deborah attended a music festival with friends.", "D30:1", "none, she recalls the experience with her pals."),
(S, "Deborah cherishes peaceful and mindful moments such as walks and yoga.", "D20:12,D20:13,D20:14,D9:7", "none, she explicitly values those moments and connects both activities with calm."),
(S, "Jolene expressed gratitude for Deborah's encouragement.", "D7:14,D7:15,D7:22,D7:23", "none, she thanks Deb and says her words mean a lot."),
(U, "Jolene shared a photo showing her snakes.", "D15:16,D15:17,D15:18,D14:4,D28:25,D28:26", "quantity, a pet snake is mentioned in the photo. Multiple snakes appearing together is uncertain from the text."),
(U, "Deborah kept photos of her mother's 1993 wedding.", "D2:3,D2:4", "other, she shows the 1993 wedding from a family album. Her own custody of the photos is unclear."),
(U, "Jolene intended to team up with local schools and centers for STEM workshops.", "D5:7,D5:9,D5:10,D5:11", "modality, she was considering the idea and keen to reach out. A settled intention to partner with both kinds of institution is unclear."),
(S, "Deborah was interested in animals and found them joyful.", "D14:5,D14:7", "none, Deborah says animals draw her and bring joy."),
(S, "Jolene said she had a routine with classes, studying and personal time.", "D26:5,D26:6", "none, she explicitly lists the three parts of her schedule."),
(S, "Jolene had yet to contact schools or centers about her volunteer program.", "D5:7,D5:10,D5:11", "none, she says she has yet to reach out and wants to finish the plan first."),
(S, "Jolene used yoga and meditation for self-care and to stay balanced and grounded.", "D16:9,D16:10,D26:6", "none, she lists both activities and describes their effects on her well-being."),
(S, "Jolene hoped to learn to surf.", "D10:18,D10:20,D10:22", "none, she wants to find the time and take a lesson."),
(S, "Jolene said her mother had died the previous year.", "D1:5,D1:6", "none, she says so directly on 23 January 2023."),
(S, "Deborah shared a photo of herself and neighbors from their local yoga class.", "D9:3,D9:5", "none, she identifies a photo together after describing hosting the class."),
(S, "Deborah loved her mother baking her pineapple birthday cakes as a child.", "D29:7,D29:8,D29:9", "none, this is her own favorite memory."),
(S, "Deborah encouraged Jolene to keep pushing forward.", "D17:13,D17:14,D17:15", "none, Deborah explicitly urges her to keep going."),
]
for c,labels in [(47,c47),(48,c48)]:
    form=base/'labels'/f'conv-{c}.json'
    data=json.loads(form.read_text())
    assert json.loads((out/f'retention-{c}.json').read_text())=={k:data[k] for k in ('states','spans')}
    claims={f'q{i:02d}':row for i,row in enumerate(labels,1)}
    assert claims.keys()==data['claims'].keys()
    data['claims']=claims
    form.write_text(json.dumps(data,indent=2)+'\n')
    print(c,Counter(''.join(data['states'].values())),Counter(v[0] for v in labels))
