from common import *
import random
# Controlled perturbations of the development panel, never used by search.
items=[
('John returned from a family road trip on December 16, 2022.','17 December, 2022 John returned from a family road trip yesterday.','17 December, 2022 John returned from his family road trip today.','John returned from a family road trip.'),
('Melanie made a pottery bowl.','Melanie made a pottery bowl.','Melanie received the bowl as a gift. Caroline made it, not Melanie.','Melanie likes pottery.'),
('Caroline had a picnic the week before July 6, 2023.','6 July, 2023 Caroline had a picnic last week.','6 July, 2023 Caroline had her first picnic today.','Caroline had a picnic.'),
('Melanie had been into art for seven years as of September 2023.','10 September, 2023 Melanie has been interested in art for seven years.','10 September, 2023 Melanie first became interested in art three months ago.','Melanie is an art enthusiast.'),
('Maria visited the beach in December 2022.','17 December, 2022 Maria went to the beach yesterday.','17 January, 2023 Maria first visited the beach yesterday.','Maria went to the beach.'),
('John made pizza with his family.','John and his family made pizza together.','John only watched. His family made the pizza without him.','John ate pizza with his family.'),
('Melanie took her children to a park on August 27, 2023.','28 August, 2023 Melanie took the children to a park yesterday. They are her own kids.','27 August, 2023 Melanie stayed home all day. Her husband took their children to the park.','27 August, 2023 The children played outside.'),
('John’s service group distributed food and supplies at a homeless shelter.','John’s service group handed out food and supplies at a shelter for people without homes.','John’s service group had intended to distribute food and supplies at the homeless shelter. The event was cancelled and the group never did.','John volunteered with a service group.')]
def cases():
    th=[(i,p,v,t) for i,(p,*xs) in enumerate(items) for v,t in zip(xs,'ECM')]
    random.Random(29).shuffle(th);return th
if __name__=='__main__':
    root=Path('reread/control');root.mkdir(exist_ok=True,parents=True)
    if sys.argv[1]=='prep':(root/'cards.txt').write_text(''.join(f'#{k+1} NEED {p}\n{v}\n' for k,(i,p,v,t) in enumerate(cases())))
    else:
        seq=''.join((root/'labels.txt').read_text().split())
        assert len(seq)==24
        table(root/'result.csv',[dict(i=k+1,case=i,expected=t,read=seq[k],match=int(t==seq[k])) for k,(i,p,v,t) in enumerate(cases())])
        print(sum(t==seq[k] for k,(_,_,_,t) in enumerate(cases())),len(seq))
