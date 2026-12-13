"""Record blinded, source-checked first assertions for the development packet."""
from pathlib import Path
import json
d=Path(__file__).resolve().parent/'labels'
def save(c,rows):
    labels=json.loads((d/f'retention-{c}.json').read_text())
    labels['claims']={f'q{i:02}':row.split('|') for i,row in enumerate(rows.strip().splitlines(),1)}
    (d/f'conv-{c}.json').write_text(json.dumps(labels,indent=1,ensure_ascii=False))
save(26,"""
U|Caroline joined an LGBTQ support group in May 2023.|D1:3,D1:5,D1:7,D10:3|other, attendance on May 7 is clear. Membership is ambiguous and the later activist group is distinct.
S|On October 13 Melanie reported a recent break from pottery because of injury.|D17:8|none, she describes getting hurt last month and taking a break.
S|On June 27 Caroline expressed interest in counseling or mental health work helping trans people with self-acceptance and mental health.|D4:11,D4:13|none, both career direction and intended focus are explicit.
S|On July 6 Melanie said her children were excited about the dinosaur exhibit.|D6:4,D6:5,D6:6|none, explicit in the exchange on the museum trip.
S|On May 8 Caroline planned to continue her education.|D1:9,D1:11|none, stated intention.
S|On July 6 Melanie reacted positively to Caroline's library idea.|D6:7,D6:8|none, she says it sounds great before asking about the books.
S|On October 22 Caroline reported passing the adoption agency interviews.|D19:1|none, she says she passed last Friday.
S|On June 9 Melanie recalled having fun on her wedding day.|D3:17,D3:18,D3:19,D3:20|none, her reply follows a question about that day.
S|On August 28 Caroline reported volunteering at an LGBTQ+ youth center.|D15:3,D15:5|none, she describes her volunteer work there.
N|On May 8 Melanie complimented Caroline on her openness and empathy.|D1:8,D1:12|other, the exchange praises courage, empathy and understanding. Openness is an added trait.
S|On July 6 Caroline reported looking further into counseling or mental health work since their previous conversation.|D6:3|none, direct statement.
X||D7:21|none, exclamation followed by a question.
S|On June 9 Caroline named friends, family and mentors among those supporting her.|D3:11,D3:13|none, all three are named as sources of strength.
S|On July 20 Melanie expressed gratitude for her family.|D10:22,D10:24|none, she says she appreciates being with them and feels lucky.
""")
save(30,"""
S|On January 29 Jon said he wanted Marley flooring for its grip, durability and ease of cleaning.|D2:8|none, he specifies all three properties.
S|On February 4 Jon described plans for a nearby dance competition the next month.|D4:11,D4:13|none, proximity and timing are stated.
S|On March 23 Gina said she worked continually on relationships and brand image for her store.|D7:5,D7:6|none, Gina explicitly confirms this.
S|On January 20 Gina recalled winning first place at regionals at age fifteen with Finding Freedom.|D1:17,D1:18,D1:19|none, she names the piece when asked about her team's win.
S|On February 1 Jon said Gina's words meant a lot to him.|D3:12,D3:13|none, direct response.
N|On January 20 Jon's dance studio focused on contemporary dance.|D1:4,D1:6,D1:8,D1:24|attribution, Jon names his personal favorite and describes several styles. The proposed studio has no stated specialty.
S|On May 11 Jon said dancing was like second nature to him.|D11:9|none, stated directly.
S|On February 1 Jon acknowledged Gina's success.|D3:2,D3:3,D3:11|none, he congratulates her on her hard work paying off.
S|On July 23 Gina urged Jon to just do it.|D19:2|none, she says this to Jon.
N|On July 21 Jon reported rehearsing hard.|D18:2,D18:10,D19:1|time, the rehearsal report occurs July 23. The July 21 discussion covers business planning and funding.
S|On January 20 Jon described rehearsing with a small group doing contemporary dance and hip-hop.|D1:24|none, both styles and group size are explicit.
S|On January 20 Jon reported losing his banking job.|D1:2|none, says he lost it yesterday.
S|On June 13 Gina approved of the idea under discussion.|D13:15,D13:16,D13:17,D13:18|none, expresses approval in an exchange on color coding.
S|On February 4 Jon was preparing for a dance competition nearby the following month.|D4:11,D4:13|none, he gives this timing and location when describing preparations.
""")
