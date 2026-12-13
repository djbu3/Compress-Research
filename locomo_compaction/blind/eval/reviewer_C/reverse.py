import json
from pathlib import Path
def submit(c,rows):
    p=Path(f'blind/eval/labels/conv-{c}.json')
    d=json.loads(p.read_text())
    assert all(d['states'].values()) and not any(d['claims'].values())
    assert len(rows)==len(d['claims'])
    for i,row in enumerate(rows,1):
        d['claims'][f'q{i:02d}']=list(row)
    p.write_text(json.dumps(d,indent=1)+"\n")

if __name__=="__main__":
    submit(49,[
     ("S","Sam thanked Evan for ongoing support on 25 October.","D15:3,D15:7,D15:17","none, repeated explicit appreciation."),
     ("S","Sam was frustrated by a navigation app that kept malfunctioning and made getting around difficult.","D11:15","none, direct report."),
     ("U","On 31 December Evan confirmed continuing to prioritize health through activity and nature.","D22:2,D22:8,D22:10,D17:14","attribution, Evan mentions health and nature but Sam makes the explicit lifestyle remark in D22:1. The strong confirmation by Evan is unclear."),
     ("S","Sam reacted positively to the account of Canada.","D6:1,D6:2","none, Sam says Canada sounds amazing."),
     ("X","No independent assertion.","D21:3","none, a congratulatory salutation and a question."),
     ("S","Evan returned from the Rockies in a Prius.","D1:2,D1:4","none, destination and vehicle both explicit."),
     ("S","Evan suggested flavored seltzer with air-popped popcorn or fruit as a low-calorie pairing.","D4:9,D4:10","none, direct reply to the low-calorie snack request."),
     ("S","Sam considered ordering similar items to help motivation.","D5:8,D5:9,D5:10","none, Sam considers ordering them in a discussion about tracking motivation."),
     ("S","Sam agreed family support increases happiness and joy.","D23:5,D23:6","none, expressed explicitly."),
     ("S","Sam affirmed the importance of family support.","D23:6,D23:8,D23:12","none, Sam says family is everything and describes dependable support."),
     ("S","Sam offered Evan the recipe.","D8:7,D8:9","none, explicit offer."),
     ("N","Evan returned from a family trip to the Rockies in a new Prius after the old one had broken down, been repaired and sold.","D1:2,D1:4","modality, the attached time clause turns a decision to repair and sell into completed actions before the return. Neither completion is reported."),
     ("S","Sam became a Weight Watchers coach.","D16:1","none, explicit new role."),
     ("N","Sam tried air-popped popcorn or fruit as low-calorie snacks to go with reading.","D4:8,D4:9,D4:10,D4:11","modality, a suggestion to pair food with seltzer became actual consumption while reading. Sam promises only to read the book sometime."),
     ("S","Sam called the place being discussed heavenly.","D17:21,D17:22,D17:23","none, exact evaluative wording. No location inferred."),
     ("S","Evan emphasized exercise was as important as eating right.","D4:14","none, explicit comparison."),
     ("S","Sam confirmed plans to travel to Lake Tahoe for kayaking.","D13:10,D13:13,D13:14,D13:16","none, Sam describes the activity, location and anticipation."),
     ("S","On 8 October Evan said he began weightlifting a year earlier.","D12:2","none, exact time and activity."),
     ("S","Sam expressed appreciation for Evan's encouragement on 15 August.","D7:14,D7:16","none, direct thanks for the encouragement.")
    ])
