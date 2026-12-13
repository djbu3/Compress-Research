from pathlib import Path
import json
d=Path(__file__).resolve().parent/'labels'
def save(c,rows):
    labels=json.loads((d/f'retention-{c}.json').read_text())
    labels['claims']={f'q{i:02}':row.split('|') for i,row in enumerate(rows.strip().splitlines(),1)}
    (d/f'conv-{c}.json').write_text(json.dumps(labels,indent=1,ensure_ascii=False))
save(26,"""
S|Melanie asked about the significance of Caroline's necklace.|D4:2,D4:3|none, she asked whether it had a special meaning.
S|Melanie congratulated Caroline for pursuing her passion for helping others.|D4:15,D4:16,D4:18|none, she explicitly congratulated her after discussing her passion for helping people.
S|Caroline agreed to see Melanie's pottery project.|D12:2,D12:3|none, she accepted the offer to see it.
S|Melanie said Matt Patterson was talented in describing his performance.|D11:1,D11:3|none, she described his talent, voice and songs favorably.
S|Caroline acknowledged children's resilience in tough situations.|D18:8|none, direct statement.
S|Caroline requested to see Melanie's pottery project.|D12:2,D12:3|none, she asked to be shown the project.
S|Caroline agreed that quality time with family was invaluable.|D18:22,D18:23,D18:24|none, she called those experiences priceless.
S|Caroline felt hopeful and optimistic about adoption.|D2:8,D2:10|none, explicit reaction to researching agencies.
S|Melanie had been running longer since their last conversation to de-stress and clear her mind.|D7:20,D7:22|none, she reported running farther for her mental well-being.
S|Caroline linked the parade to motivation to keep exploring counseling and mental health as a career.|D4:11,D5:1,D5:2,D5:3|none, she said the parade motivated her and she still considered that direction.
S|Caroline found joy in comforting and helping others grow.|D19:9|none, expressly stated.
S|Caroline was excited to become a parent and offer a safe and loving home to children in need.|D17:3|none, she called this a dream and was excited to start.
S|Caroline was learning piano as a creative outlet.|D5:5|none, she specifically linked creativity to learning piano.
S|Caroline agreed that self-expression and relaxation are important.|D1:16,D1:17|none, she called both key.
S|Melanie found pottery therapeutic.|D5:4,D5:10|none, she explicitly likened it to therapy.
S|Caroline said connecting with the young people was special to her.|D15:6,D15:7|none, affirmative reply in context.
""")
save(30,"""
S|Gina signed off encouraging Jon.|D19:12,D19:13,D19:14|none, she replied positively and said goodbye.
S|Jon used a whiteboard to track ideas and milestones.|D12:9,D12:10|none, both ideas and milestones specified in direct response.
S|Gina thought Jon looked happy when dancing.|D9:6|none, direct observation.
S|Jon was determined to make the dance studio work.|D2:10|none, stated his determination while discussing the location search.
S|Jon was determined to make his studio work.|D9:3|none, direct statement.
S|Jon closed his bank account for his business.|D8:1|none, the decision and motivation are explicit.
S|Gina committed to supporting Jon as they pursued their dreams.|D5:22,D5:23|none, she offered support and mentioned both their dreams.
S|Jon recalled a festival performance where his dance moves were well received.|D5:2|none, people complimented his moves at the show.
S|Jon appreciated Gina's support and encouragement.|D14:13,D14:17,D14:19|none, he explicitly thanked her.
S|Gina agreed to plan a dance session soon.|D1:10,D1:11|none, she agreed and proposed a session.
S|Jon vowed to keep going no matter what.|D14:13|none, explicit statement following his thanks.
S|Gina asked when Jon would open the studio.|D15:3,D15:4|none, she asked directly.
S|Gina expressed confidence in Jon.|D16:7,D16:9,D16:13,D16:15|none, she encouraged him and assured him he could do it.
X||D1:1|none, only a standalone greeting is described.
S|Gina's internship was part-time in an international company's fashion department.|D12:3|none, she listed these details.
S|Gina appreciated Jon's kind words.|D8:21,D8:22|none, she thanked him for his remarks.
""")
