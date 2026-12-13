"""Frozen annotations of the first testable assertion per sampled record."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent/'labels'
labels=json.loads((p/'retention-41.json').read_text())
labels['claims']={
'q01':['S','John was passionate about improving local education and infrastructure.','D1:8','none, explicitly named as passions and priorities.'],
'q02':['S','John reported recently failing the military aptitude test.','D3:11','none, he explicitly reported the recent failure.'],
'q03':['S','John and the group are considering initiatives for underserved communities to access education, mentorship, job training and resume building.','D3:6,D3:7','none, he named all four as areas for future projects.'],
'q04':['S','Maria and John value family time and quality connections.','D2:14,D2:17,D2:18,D2:19,D2:20,D2:27','none, both agree on the value of time with loved ones and family.'],
'q05':['S','John considered investing in future generations important.','D2:6','none, he called this key to providing tools for success.'],
'q06':['N','John talked with a local person who shared inspiring stories about education.','D2:2,D2:3,D2:4,D2:5','attribution, the source reports an unnamed person and stories that motivated John. Neither the residence of the speaker nor the subject of the stories is given.'],
'q07':['S','Maria reacted positively to learning about John’s interests.','D1:8,D1:9','none, a verbatim expression of pleasure followed the description of his priorities.'],
'q08':['S','John and his family made pizza together.','D2:23,D2:24','none, John described picking out toppings together.'],
'q09':['S','John hoped to get into local politics.','D1:6','none, his hope is explicit.'],
'q10':['S','John and Maria appreciate nature and simple joys.','D3:12,D3:14,D3:15,D3:16,D3:17','none, both link nature and appreciation of simple pleasures.'],
'q11':['S','Maria emphasized that nature can help her slow down and enjoy little things.','D3:12','none, she explicitly made this connection.'],
'q12':['S','Maria responded positively to John joining the service group.','D3:1,D3:2','none, she called it amazing news.'],
'q13':['S','Maria shared a photo taken at the beach the previous month during sunset.','D3:13,D3:14,D3:15','none, she placed the photo at the beach last month and described watching the sunset in that context.'],
'q14':['S','Maria reaffirmed her support for John.','D3:11,D3:12','none, she said she had his back after hearing about his stress.'],
'q15':['N','Maria donated her old car to a homeless shelter where she volunteered on 22 December 2022.','D2:1','time, the report date was 22 December and the donation was yesterday, 21 December. The record explicitly appends the report date to the event.'],
'q16':['S','Maria said it was inspiring to share with like-minded individuals.','D3:3,D3:4','none, this reproduces her response.'],
'q17':['S','Maria volunteered at a homeless shelter.','D1:3','none, stated directly.'],
'q18':['S','John and the service group conducted food and supply distribution at a homeless shelter.','D3:4,D3:5','none, John described holding events and going to a shelter to distribute both.'],
'q19':['S','John and the service group organized a toy drive for children in need.','D3:5','none, John explicitly described this project.'],
'q20':['S','John valued family time and emotional support.','D2:10,D2:12,D2:14','none, he described drawing strength from family and how much their time meant to him.'],
'q21':['S','Maria thought John’s family looked cheerful and loving in the picture.','D2:10,D2:11','none, verbatim comment on his family photo.'],
'q22':['S','John recalled taking beach photos with a film camera as a child.','D3:15','none, he linked his childhood film camera and many beach photos in the same recollection.'],
'q23':['S','John was motivated by his childhood experiences of inadequate education and deteriorating neighborhood infrastructure.','D1:8,D1:9,D1:10','none, he gave these experiences as reasons for his interests.'],
'q24':['S','Maria continued supporting John emotionally.','D2:9,D3:10,D3:11,D3:12','none, she encouraged him in successive conversations.'],
'q25':['S','John joined a service-focused online group.','D3:1','none, he said he joined last week. The leading date is a report timestamp.'],
'q26':['S','John recalled taking beach photos with a film camera as a child.','D3:15','none, he linked his childhood film camera and many beach photos in the same recollection.']
}
(p/'conv-41.json').write_text(json.dumps(labels,indent=1,ensure_ascii=False))
