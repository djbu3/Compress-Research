# Evidence casebook

First example encountered per state and type in fixed history and question order. Evidence only. The numbers are zero-based local record positions. Each bracketed group is jointly required, groups are alternatives. The block immediately below the claims shows the complete delivered text in rank order. A hit requires a sufficient route. Partial means some, miss means no credited portion, absent means incomplete even in the store, and conflict marks an incompatible stored premise. E, M and C stand for sufficient, missing and conflicting.

## raw_all · hit · conversation 42, question 0

Is it likely that Nate has friends besides Joanna?

Full E. Returned E with 8 records and 239 tokens. Route IDs [[0], [1], [2], [3]].

- 0. Nate had fun with his video game teammates. Support [(6,)]. Conflicts [].

- 1. Nate has old friends from tournaments. Support [(281,)]. Conflicts [].

- 2. Nate plays Street Fighter with friends. Support [(187,)]. Conflicts [].

- 3. Nate helped friends at an international tournament. Support [(531,)]. Conflicts [].

> 241. 25 May, 2022 Nate| They actually didn't share a whole lot in common with me besides the love of animals, but I think that was all we needed to share in common to be good friends!
>
> 242. 25 May, 2022 Joanna| That's really cool that you can just go out and meet people like that, keep it up Nate!
>
> 274. 3 June, 2022 Joanna| Sounds like fun! It's good to have friends that share your interests!
>
> 275. 3 June, 2022 Nate| For sure! They asked for some tips in how to improve their game, so I said I could help.
>
> 240. 25 May, 2022 Joanna| Awesome! Did you get to know the couple very well? What were they like?
>
> 280. 3 June, 2022 Joanna| Oh? Are you going to invite your tournament friends?
>
> 281. 3 June, 2022 Nate| Definitely! And some old friends and teamates from other tournaments.
>
> 273. 3 June, 2022 Nate| I talked to some of the guys at the tournament afterwards, and they said they wanted to hang out later!
>

Relevant records outside the delivered prefix include

> 6. 21 January, 2022 Nate| The game was called Counter-Strike: Global Offensive, and me and my team had a blast to the very end!
>
> 187. 2 May, 2022 Nate| Thanks! I usually play CS:GO, but I tried my hand at the local Street Fighter tournament this time since I play that game a lot with my friends, and turns out I'm really good!
>
> 531. 4 November, 2022 Nate| Just been helping some friends reset their high scores at the international tournament. It's been fun!
>

## raw_all · partial · conversation 42, question 1

What kind of interests do Joanna and Nate share?

Full E. Returned M with 7 records and 238 tokens. Route IDs [[4, 5, 6, 7], [4, 5, 8, 9]].

- 4. Joanna enjoys watching movies. Support [(9,), (13,), (15,), (17,), (67,), (172,), (182,), (425, 426), (459,), (461,), (465,)]. Conflicts [].

- 5. Nate enjoys watching movies. Support [(10,), (12,), (16,), (173,), (174, 175), (423,), (425,), (456,), (458,), (461, 462), (570,)]. Conflicts [].

- 6. Nate bakes desserts. Support [(62,), (84,)]. Conflicts [].

- 7. Joanna makes desserts. Support [(190,), (193,), (194,), (364,), (388,), (389,), (390,), (406,), (410,), (418, 419)]. Conflicts [].

- 8. Nate enjoyed making coconut milk ice cream. Support [(54, 58), (54, 64), (349, 350), (624,)]. Conflicts [].

- 9. Joanna enjoyed making dairy-free desserts. Support [(194,), (388,), (410,), (418, 419)]. Conflicts [].

> 445. 9 October, 2022 Joanna| That looks awesome! I'm glad you met people who share your interests - that definitely makes experiences more fun..
>
> 446. 9 October, 2022 Nate| I also met some people who also played this boardgame I love, so I joined in. We had a lot in common and hit it off. It's great when shared hobbies can bond people!
>
> 10. 21 January, 2022 Nate| Playing video games and watching movies are my main hobbies.
>
> 11. 21 January, 2022 Joanna| Cool, Nate! So we both have similar interests. What type of movies do you like best?
>
> 241. 25 May, 2022 Nate| They actually didn't share a whole lot in common with me besides the love of animals, but I think that was all we needed to share in common to be good friends!
>
> 242. 25 May, 2022 Joanna| That's really cool that you can just go out and meet people like that, keep it up Nate!
>
> 274. 3 June, 2022 Joanna| Sounds like fun! It's good to have friends that share your interests!
>

Relevant records outside the delivered prefix include

> 9. 21 January, 2022 Joanna| Yeah! Besides writing, I also enjoy reading, watching movies, and exploring nature. Anything else you enjoy doing, Nate?
>
> 12. 21 January, 2022 Nate| I love action and sci-fi movies, the effects are so cool! What about you, what's your favorite genre?
>
> 13. 21 January, 2022 Joanna| I'm all about dramas and romcoms. I love getting immersed in the feelings and plots.
>
> 15. 21 January, 2022 Joanna| Yeah, totally! Have you seen this romantic drama that's all about memory and relationships? It's such a good one.
>
> 16. 21 January, 2022 Nate| Oh cool! I might check that one out some time soon! I do love watching classics.
>
> 17. 21 January, 2022 Joanna| Yep, that movie is awesome. I first watched it around 3 years ago. I even went out and got a physical copy!
>
> 54. 7 February, 2022 Nate| Thanks, Joanna. Not much has changed for me, but I just discovered that I can make coconut milk icecream and gave it a try. It was actually pretty good, so I'm proud of myself.
>
> 58. 7 February, 2022 Nate| Yep, it could be fun! I'm looking forward to trying out different flavors and toppings.
>

## raw_all · miss · conversation 42, question 6

How long has Nate had his first two turtles?

Full E. Returned M with 7 records and 254 tokens. Route IDs [[17]].

- 17. Nate had his two turtles for three years. Support [(33, 35)]. Conflicts [].

> 32. 23 January, 2022 Joanna| Awww! How long have you had them?
>
> 33. 23 January, 2022 Nate| I've had them for 3 years now and they bring me tons of joy!
>
> 516. 25 October, 2022 Joanna| That's super cool! I never knew turtles could be so interesting until I met your turtles. Wow!
>
> 517. 25 October, 2022 Nate| I've always liked turtles since I was a boy, so I know all about them!
>
> 104. 18 March, 2022 Nate| Pets definitely bring tons of joy. They are always there for us and they're so cute! Relaxing with them is a great way to chill.
>
> 105. 18 March, 2022 Joanna| I wish I wasn't allergic! I would get two turtles today if I could! I found out recently I'm allergic to cockroaches as well, so who knows if I'll ever get a pet.
>
> 106. 18 March, 2022 Nate| Sorry! Maybe there are other animals you could consider! In the meantime though, I'll be sure to send you pics of my turtles so you can still watch them grow without getting too close.
>

Relevant records outside the delivered prefix include

> 35. 23 January, 2022 Nate| Thanks! The turtles might be small, but both sure have big personalities. I really reccomend having something like these little guys for times of stress.
>

## event_all · hit · conversation 42, question 0

Is it likely that Nate has friends besides Joanna?

Full E. Returned E with 12 records and 255 tokens. Route IDs [[0], [1], [2], [3]].

- 0. Nate had fun with his video game teammates. Support [(1,)]. Conflicts [].

- 1. Nate has old friends from tournaments. Support []. Conflicts [].

- 2. Nate plays Street Fighter with friends. Support [(130,)]. Conflicts [].

- 3. Nate helped friends at an international tournament. Support [(330,)]. Conflicts [].

> 165. 20 May, 2022 Joanna values their friendship and the feedback they exchange.
>
> 166. 20 May, 2022 Nate encourages her to keep pursuing her dreams and talents.
>
> 164. 20 May, 2022 Joanna thanks Nate for his support, saying it makes her journey easier.
>
> 329. 4 November, 2022 Joanna is working on a challenging but fulfilling new writing project.
>
> 330. 4 November, 2022 Nate is helping friends reset high scores at the international gaming tournament.
>
> 191. 3 June, 2022 Nate expressed interest in joining Joanna’s hiking trip in the future.
>
> 192. 3 June, 2022 Nate and Joanna exchanged well-wishes before parting ways.
>
> 102. 17 April, 2022 19 May Joanna offers to convince Nate to hike with her someday.
>
> 103. 17 April, 2022 19 May Nate admits he likes nature and finds peace in pets and hobbies.
>
> 346. 7 November, 2022 Nate started playing Xeonoblade Chronicles after friends recommended it.
>
> 347. 7 November, 2022 Joanna appreciates when Nate receives movie recommendations from her.
>
> 50. 25 February, 2022 Nate made chocolate and vanilla swirl ice cream for a friend.
>

Relevant records outside the delivered prefix include

> 1. 21 January, 2022 Nate and his team had a blast playing Counter-Strike: Global Offensive to the very end.
>
> 130. 2 May, 2022 19 May: Nate practices CS:GO and plays Street Fighter with friends regularly.
>

## event_all · partial · conversation 42, question 1

What kind of interests do Joanna and Nate share?

Full E. Returned M with 11 records and 238 tokens. Route IDs [[4, 5, 6, 7], [4, 5, 8, 9]].

- 4. Joanna enjoys watching movies. Support [(2,), (5,), (10,), (289,)]. Conflicts [].

- 5. Nate enjoys watching movies. Support [(3,), (4,), (12,), (121,), (269,)]. Conflicts [].

- 6. Nate bakes desserts. Support [(40,)]. Conflicts [].

- 7. Joanna makes desserts. Support [(131,), (132,), (133,), (135,), (235,), (244,), (246,), (248,), (262,), (263,), (266,)]. Conflicts [].

- 8. Nate enjoyed making coconut milk ice cream. Support []. Conflicts [].

- 9. Joanna enjoyed making dairy-free desserts. Support [(135,)]. Conflicts [].

> 104. 17 April, 2022 19 May Joanna describes nature as her haven, calming worries and restoring peace.
>
> 105. 17 April, 2022 19 May Nate shares that spending time with pets and hobbies brings him joy.
>
> 191. 3 June, 2022 Nate expressed interest in joining Joanna’s hiking trip in the future.
>
> 192. 3 June, 2022 Nate and Joanna exchanged well-wishes before parting ways.
>
> 2. 21 January, 2022 Joanna enjoys reading, watching movies, and exploring nature.
>
> 3. 21 January, 2022 Nate's main hobbies are playing video games and watching movies.
>
> 144. 12 May, 2022 Nate expresses interest in hiking with Joanna.
>
> 145. 12 May, 2022 Nate says he might write a drama inspired by nature.
>
> 251. 5 September, 2022 Nate invites Joanna to join him in baking, citing shared creativity as a bonding activity.
>
> 252. 5 September, 2022 Joanna agrees, valuing Nate’s input as a fellow chef.
>
> 143. 12 May, 2022 Joanna thinks hiking has transformed her perspective and sense of self.
>

Relevant records outside the delivered prefix include

> 4. 21 January, 2022 Nate loves action and sci-fi movies for their special effects.
>
> 5. 21 January, 2022 Joanna prefers dramas and romcoms for their emotional depth and plots.
>
> 10. 21 January, 2022 Joanna considers the romantic drama about memory and relationships one of her favorites.
>
> 12. 21 January, 2022 Nate likes classic movies and is interested in watching the romantic drama.
>
> 40. 7 February, 2022 19 May Nate shares he made a dairy-free chocolate cake with berries the previous day.
>
> 121. 21 April, 2022 Nate enjoys fantasy and sci-fi movies for their imaginative storytelling.
>
> 131. 2 May, 2022 19 May: Joanna made a dairy-free vanilla cake with strawberry filling and coconut cream frosting.
>
> 132. 2 May, 2022 19 May: Joanna tested dairy-free dessert recipes for friends and family.
>

## event_all · absent · conversation 42, question 6

How long has Nate had his first two turtles?

Full M. Returned M with 10 records and 255 tokens. Route IDs [[17]].

- 17. Nate had his two turtles for three years. Support []. Conflicts [].

> 18. 23 January, 2022 Nate has had his turtles for three years.
>
> 19. 23 January, 2022 Nate’s turtles have big personalities and bring him joy during stressful times.
>
> 17. 23 January, 2022 Joanna hopes producers and directors will check out her screenplay.
>
> 365. 9 November, 2022 2024-04-05 Nate got a third turtle after seeing one at a pet store.
>
> 366. 9 November, 2022 2024-04-05 Nate now has three turtles in a large tank; he finds them peaceful and joyful.
>
> 367. 9 November, 2022 2024-04-05 Joanna will visit Nate’s home to watch the turtles from a distance.
>
> 71. 18 March, 2022 Joanna says she would get two turtles today if not for her allergies.
>
> 72. 18 March, 2022 Nate offers to send Joanna photos of his turtles to watch without close contact.
>
> 340. 7 November, 2022 Nate’s turtles bring him joy and calm, and he has grown fond of them.
>
> 341. 7 November, 2022 Joanna finds happiness in creating stories and seeing them come to life.
>

## event_all · miss · conversation 42, question 29

When is Joanna going to make Nate's ice cream for her family?

Full E. Returned M with 10 records and 243 tokens. Route IDs [[47]].

- 47. Joanna planned to make Nate's vegan ice cream for her family the weekend of 24 June 2022. Support [(208, 209, 210)]. Conflicts [].

> 209. 24 June, 2022 Nate agreed to send the vegan ice cream recipe tomorrow.
>
> 210. 24 June, 2022 Joanna planned to make the vegan ice cream for her family this weekend.
>
> 111. 17 April, 2022 19 May Joanna plans to make Nate’s ice cream tonight due to lactose intolerance.
>
> 112. 17 April, 2022 19 May Nate agrees to share the recipe and asks Joanna to report back on the result.
>
> 229. 14 August, 2022 19 May: Nate offered Joanna the recipe for his creamy, dairy-free coconut milk ice cream.
>
> 230. 14 August, 2022 19 May: Joanna accepted the recipe and expressed excitement to bake it for her family.
>
> 110. 17 April, 2022 19 May Nate freezes the ice cream in an ice cream maker after chilling.
>
> 211. 24 June, 2022 Joanna’s family enjoys new recipes from her.
>
> 212. 24 June, 2022 Nate expressed confidence her family would like the ice cream.
>
> 213. 24 June, 2022 Joanna thanked Nate for his support and promised to update him.
>

Relevant records outside the delivered prefix include

> 208. 24 June, 2022 Nate shared vegan ice cream with his vegan diet group.
>

## atom_all · miss · conversation 42, question 0

Is it likely that Nate has friends besides Joanna?

Full E. Returned M with 13 records and 247 tokens. Route IDs [[0], [1], [2], [3]].

- 0. Nate had fun with his video game teammates. Support [(0, 3)]. Conflicts [].

- 1. Nate has old friends from tournaments. Support [(410,)]. Conflicts [].

- 2. Nate plays Street Fighter with friends. Support [(281,)]. Conflicts [].

- 3. Nate helped friends at an international tournament. Support [(768,)]. Conflicts [].

> 404. 3 June, 2022 Nate enjoys helping people.
>
> 405. 3 June, 2022 Joanna is hiking with some friends this weekend.
>
> 205. 17 April, 2022 Joanna has not talked with Nate in a while.
>
> 206. 17 April, 2022 Joanna has been reading a lot in the past week.
>
> 204. 17 April, 2022 Nate and Joanna last spoke several days before the report.
>
> 887. 11 November, 2022 Joanna said it was great catching up with Nate.
>
> 888. 11 November, 2022 Joanna told Nate to take it easy.
>
> 350. 20 May, 2022 Nate is proud of Joanna for staying true to herself.
>
> 351. 20 May, 2022 Joanna feels supported by Nate.
>
> 542. 5 September, 2022 Nate and Joanna have not spoken in a long time.
>
> 543. 5 September, 2022 Nate recently participated in a video game tourney and did not perform well.
>
> 820. 7 November, 2022 Joanna and Nate agree to keep making great memories and supporting each other.
>
> 821. 7 November, 2022 Joanna and Nate agree to keep reaching for their dreams and making them happen.
>

Relevant records outside the delivered prefix include

> 0. 21 January, 2022 Nate won his first video game tournament last week.
>
> 3. 21 January, 2022 Nate and his team had a blast to the very end.
>
> 281. 2 May, 2022 Nate played Street Fighter with friends.
>
> 410. 3 June, 2022 Nate will also invite old friends and teammates from other tournaments.
>
> 768. 4 November, 2022 Nate has been helping friends reset their high scores at the international tournament.
>

## atom_all · partial · conversation 42, question 1

What kind of interests do Joanna and Nate share?

Full E. Returned M with 12 records and 248 tokens. Route IDs [[4, 5, 6, 7], [4, 5, 8, 9]].

- 4. Joanna enjoys watching movies. Support [(4,), (7,), (8,), (13,), (257,), (271,), (670,), (671,)]. Conflicts [].

- 5. Nate enjoys watching movies. Support [(5,), (6,), (16,), (258,), (259,), (615,), (660,), (668,), (669,)]. Conflicts [].

- 6. Nate bakes desserts. Support [(78,), (79,)]. Conflicts [].

- 7. Joanna makes desserts. Support [(286,), (287,), (297,), (298,), (299,), (518,), (545, 546), (547,), (550,), (551,), (579,), (589,), (605,)]. Conflicts [].

- 8. Nate enjoyed making coconut milk ice cream. Support []. Conflicts [].

- 9. Joanna enjoyed making dairy-free desserts. Support [(297,), (299,)]. Conflicts [].

> 552. 5 September, 2022 Joanna plans to share more recipes with Nate soon.
>
> 553. 5 September, 2022 Nate expressed interest in joining Joanna for baking or cooking.
>
> 554. 5 September, 2022 Nate suggested using dairy-free margarine or coconut oil instead of butter in baking.
>
> 843. 9 November, 2022 Nate wants to share his love of gaming and connect with others who enjoy it.
>
> 844. 9 November, 2022 Joanna advised Nate to watch other people's videos first to understand what his audience likes.
>
> 4. 21 January, 2022 Joanna enjoys writing, reading, watching movies, and exploring nature.
>
> 5. 21 January, 2022 Nate's main hobbies are playing video games and watching movies.
>
> 501. 14 August, 2022 Joanna appreciated Nate sharing his love for dairy-free desserts.
>
> 502. 14 August, 2022 Joanna plans to surprise her family with something delicious.
>
> 638. 6 October, 2022 Nate shared encouragement with Joanna.
>
> 639. 6 October, 2022 Joanna made a cute little bookmark for a lady at her writing club.
>
> 99. 25 February, 2022 Joanna expressed interest in trying Nate's dairy-free recipe.
>

Relevant records outside the delivered prefix include

> 6. 21 January, 2022 Nate loves action and sci-fi movies because of the special effects.
>
> 7. 21 January, 2022 Joanna's favorite movie genre is dramas and romcoms.
>
> 8. 21 January, 2022 Joanna loves movies that immerse viewers in feelings and plots.
>
> 13. 21 January, 2022 Joanna considers the romantic drama one of her favorites.
>
> 16. 21 January, 2022 Nate enjoys watching classic movies.
>
> 78. 7 February, 2022 Nate made a dairy-free chocolate cake with berries on it.
>
> 79. 7 February, 2022 Nate made the dairy-free chocolate cake the other day.
>
> 257. 21 April, 2022 Joanna enjoys dramas and emotionally-driven films.
>

## atom_all · hit · conversation 42, question 3

When did Nate win his first video game tournament?

Full E. Returned E with 13 records and 242 tokens. Route IDs [[10]].

- 10. Nate won his first video game tournament the week before 21 January 2022. Support [(0,)]. Conflicts [].

> 0. 21 January, 2022 Nate won his first video game tournament last week.
>
> 1. 21 January, 2022 The tournament was in a team shooter game.
>
> 450. 10 July, 2022 Nate won his fourth video game tournament on Friday.
>
> 451. 10 July, 2022 The video game tournament was online.
>
> 395. 3 June, 2022 Nate won a regional video game tournament last week.
>
> 396. 3 June, 2022 Nate met new people at the video game tournament.
>
> 609. 6 October, 2022 Nate won a big video game tournament last week.
>
> 610. 6 October, 2022 Nate earned money from winning the video game tournament.
>
> 449. 10 July, 2022 2024-04-05
>
> 611. 6 October, 2022 Nate saved some of the money from the tournament.
>
> 394. 3 June, 2022 Nate asked if something specific happened with the company.
>
> 246. 21 April, 2022 Nate's gaming tournament is his fourth one.
>
> 247. 21 April, 2022 Joanna remembers her first play and was so nervous she forgot her lines.
>

## atom_all · absent · conversation 42, question 6

How long has Nate had his first two turtles?

Full M. Returned M with 14 records and 242 tokens. Route IDs [[17]].

- 17. Nate had his two turtles for three years. Support []. Conflicts [].

> 27. 23 January, 2022 Nate has had turtles for three years.
>
> 28. 23 January, 2022 Nate's turtles have big personalities.
>
> 26. 23 January, 2022 Nate said he hopes the screenplay is well received.
>
> 850. 9 November, 2022 Nate now has three turtles.
>
> 851. 9 November, 2022 Nate saw another turtle at a pet store and decided to get it.
>
> 849. 9 November, 2022 Nate got a new turtle friend.
>
> 852. 9 November, 2022 Nate's turtle tank is big enough for three turtles.
>
> 874. 11 November, 2022 Nate enjoys having his turtles around.
>
> 875. 11 November, 2022 Nate finds his turtles cool.
>
> 732. 25 October, 2022 Nate finds his turtles to be great companions.
>
> 733. 25 October, 2022 Nate has liked turtles since he was a boy.
>
> 731. 25 October, 2022 Nate enjoys having his turtles around.
>
> 734. 25 October, 2022 Joanna has not seen Nate’s turtles before.
>
> 224. 17 April, 2022 Nate has turtles that he enjoys watching play.
>

## atom_all · conflict · conversation 42, question 64

When did Nate win a big Valorant tourney?

Full C. Returned C with 13 records and 249 tokens. Route IDs [[107]].

- 107. Nate won a Valorant tournament on 5 November 2022. Support []. Conflicts [(786,)].

> 786. 7 November, 2022 Nate won the final of a big Valorant tournament on Saturday, June 2, 2024.
>
> 787. 7 November, 2022 Nate felt strong emotions when he saw his name as the champion of the Valorant tournament.
>
> 785. 7 November, 2022 June 5, 2024
>
> 788. 7 November, 2022 Nate has been preparing for other tournaments since the Valorant tournament.
>
> 398. 3 June, 2022 Nate described winning the tournament as a confidence boost.
>
> 399. 3 June, 2022 Nate said his hard work paid off through the tournament victory.
>
> 609. 6 October, 2022 Nate won a big video game tournament last week.
>
> 610. 6 October, 2022 Nate earned money from winning the video game tournament.
>
> 277. 2 May, 2022 Nate won a tournament last week.
>
> 278. 2 May, 2022 Nate won his second tournament.
>
> 397. 3 June, 2022 Nate found connecting with fellow gamers enjoyable.
>
> 789. 7 November, 2022 Nate has been busy with tournament preparation.
>
> 395. 3 June, 2022 Nate won a regional video game tournament last week.
>

## event_density1000 · absent · conversation 42, question 0

Is it likely that Nate has friends besides Joanna?

Full M. Returned M with 10 records and 242 tokens. Route IDs [[0], [1], [2], [3]].

- 0. Nate had fun with his video game teammates. Support []. Conflicts [].

- 1. Nate has old friends from tournaments. Support []. Conflicts [].

- 2. Nate plays Street Fighter with friends. Support []. Conflicts [].

- 3. Nate helped friends at an international tournament. Support []. Conflicts [].

> 43. 7 November, 2022 Nate started playing Xeonoblade Chronicles after friends recommended it.
>
> 6. 7 February, 2022 19 May Joanna asks if Nate has seen any good movies recently.
>
> 9. 7 February, 2022 19 May Joanna confirms she will be the first to hear about Nate’s movie views.
>
> 8. 7 February, 2022 19 May Nate promises to share movie thoughts with Joanna when finished.
>
> 26. 5 June, 2022 19 May: Joanna shared a photo of her cork board with Nate.
>
> 33. 6 October, 2022 19 May: Nate made a bookmark for Joanna as encouragement.
>
> 39. 25 October, 2022 10/04: Nate has always liked turtles since childhood.
>
> 12. 17 April, 2022 19 May Joanna expresses desire to make Nate’s dairy-free ice cream.
>
> 23. 5 June, 2022 19 May: Nate noticed a Spider-Man pin on Joanna’s purse during their last meeting.
>
> 18. 2 May, 2022 19 May: Nate praised Joanna’s dairy-free cake and called her talented.
>

## event_density1000 · hit · conversation 42, question 3

When did Nate win his first video game tournament?

Full E. Returned E with 10 records and 237 tokens. Route IDs [[10]].

- 10. Nate won his first video game tournament the week before 21 January 2022. Support [(0,)]. Conflicts [].

> 0. 21 January, 2022 Nate won his first video game tournament last week in Counter-Strike: Global Offensive.
>
> 27. 10 July, 2022 Nate won his fourth video game tournament online on Friday.
>
> 21. 3 June, 2022 Nate won a regional video game tournament last week and met new gamers.
>
> 30. 6 October, 2022 19 May: Nate won a major video game tournament last week and earned significant cash.
>
> 15. 2 May, 2022 19 May: Nate won his second tournament last week playing Street Fighter.
>
> 16. 2 May, 2022 19 May: Nate won a Street Fighter tournament against a finalist who shook his hand.
>
> 35. 9 October, 2022 Nate attended a game convention last Friday and met new people outside his usual circle.
>
> 41. 7 November, 2022 Nate won the Valorant tournament final last Saturday and felt intense emotion.
>
> 8. 7 February, 2022 19 May Nate promises to share movie thoughts with Joanna when finished.
>
> 29. 14 September, 2022 Nate taught vegan ice cream recipes on his cooking show last Monday.
>

## event_density1000 · miss · conversation 42, question 21

Who was the new addition to Nate's family in May 2022?

Full E. Returned M with 10 records and 249 tokens. Route IDs [[38]].

- 38. Nate introduced Max as a new family member in May 2022. Support [(20,)]. Conflicts [].

> 46. 11 November, 2022 Nate took his turtles to the beach in Tampa yesterday.
>
> 9. 7 February, 2022 19 May Joanna confirms she will be the first to hear about Nate’s movie views.
>
> 16. 2 May, 2022 19 May: Nate won a Street Fighter tournament against a finalist who shook his hand.
>
> 7. 7 February, 2022 19 May Nate says he hasn’t seen anything new recently.
>
> 25. 5 June, 2022 19 May: Nate bought the Iron Man figure as a reminder to stay focused on his goals.
>
> 13. 17 April, 2022 19 May Nate freezes the ice cream in an ice cream maker after chilling.
>
> 35. 9 October, 2022 Nate attended a game convention last Friday and met new people outside his usual circle.
>
> 14. 2 May, 2022 19 May: Joanna watched The Lord of the Rings Trilogy after Nate's recommendation.
>
> 12. 17 April, 2022 19 May Joanna expresses desire to make Nate’s dairy-free ice cream.
>
> 8. 7 February, 2022 19 May Nate promises to share movie thoughts with Joanna when finished.
>

Relevant records outside the delivered prefix include

> 20. 20 May, 2022 Nate shares he adopted a energetic puppy named Max last week.
>

## event_density1000 · partial · conversation 42, question 63

What video games does Nate play?

Full E. Returned M with 10 records and 235 tokens. Route IDs [[102, 103, 104, 105, 106]].

- 102. Nate played Valorant. Support [(41,)]. Conflicts [].

- 103. Nate played Counter-Strike Global Offensive. Support [(0,)]. Conflicts [].

- 104. Nate played Xenoblade Chronicles. Support [(43,)]. Conflicts [].

- 105. Nate played Street Fighter. Support [(15,), (16,)]. Conflicts [].

- 106. Nate played Cyberpunk 2077. Support [(36,)]. Conflicts [].

> 27. 10 July, 2022 Nate won his fourth video game tournament online on Friday.
>
> 21. 3 June, 2022 Nate won a regional video game tournament last week and met new gamers.
>
> 0. 21 January, 2022 Nate won his first video game tournament last week in Counter-Strike: Global Offensive.
>
> 30. 6 October, 2022 19 May: Nate won a major video game tournament last week and earned significant cash.
>
> 43. 7 November, 2022 Nate started playing Xeonoblade Chronicles after friends recommended it.
>
> 36. 9 October, 2022 Nate enjoys playing Cyberpunk 2077 and recently watched the movie Inception.
>
> 35. 9 October, 2022 Nate attended a game convention last Friday and met new people outside his usual circle.
>
> 15. 2 May, 2022 19 May: Nate won his second tournament last week playing Street Fighter.
>
> 7. 7 February, 2022 19 May Nate says he hasn’t seen anything new recently.
>
> 6. 7 February, 2022 19 May Joanna asks if Nate has seen any good movies recently.
>

Relevant records outside the delivered prefix include

> 16. 2 May, 2022 19 May: Nate won a Street Fighter tournament against a finalist who shook his hand.
>
> 41. 7 November, 2022 Nate won the Valorant tournament final last Saturday and felt intense emotion.
>

## raw_all · absent · conversation 44, question 70

What type of training was the workshop Audrey signed up for in May 2023?

Full M. Returned M with 5 records and 240 tokens. Route IDs [[126]].

- 126. In May 2023 Audrey signed up for positive reinforcement training. Support []. Conflicts [].

> 137. 11 May, 2023 Audrey| I know right? I saw this workshop flyer at my local pet store. It was a positive reinforcement training class and I wanted to give it a shot. The volunteer in the store was nice enough to let me meet their dog – he was so friendly and playful!
>
> 138. 11 May, 2023 Andrew| Cool! Positive reinforcement can really help you bond with your dogs. Do you think they'll catch on quickly?
>
> 136. 11 May, 2023 Andrew| That's awesome! Glad have the opportunity to bond with your pets. That workshop sounds cool. Where did you hear about it? And the one in the picture is adorable!
>
> 134. 11 May, 2023 Audrey| Hey Andrew! That hike sounds great. Nature is good for the soul, right? My week's been good - taking care of my four doggies and making sure they're happy and healthy took up most of my free time. Also, exciting news!
>
> 135. I signed up for a workshop about bonding with my pet next month. Can't wait to learn new stuff and strengthen my bond with my pets. What's up with you?
>

## event_all · conflict · conversation 48, question 17

When did Jolene buy her pet Seraphim?

Full C. Returned C with 9 records and 239 tokens. Route IDs [[34], [35]].

- 34. Jolene bought Seraphim about a year before January 27, 2023. Support [(19,)]. Conflicts [(164,)].

- 35. Jolene got Seraphim in 2022. Support [(19,)]. Conflicts [(164,)].

> 164. 26 June, 2023 Jolene: She bought Seraphim, a calm aquarium pet, the day before yesterday.
>
> 165. 26 June, 2023 Deborah: Seraphim brings peace and joy to Jolene’s daily life.
>
> 19. 27 January, 2023 Jolene bought Seraphim in Paris a year ago.
>
> 20. 27 January, 2023 Jolene and her partner played "Detroit" on console last week.
>
> 18. 27 January, 2023 Jolene’s second snake Seraphim slinked out of her cage while gaming, coiling next to her.
>
> 163. 26 June, 2023 Deborah: I tried Dancer Pose (Natarajasana) at the yoga retreat.
>
> 89. 2 March, 2023 Jolene took Seraphim to the park last Sunday; the snake was tamed and curious.
>
> 90. 2 March, 2023 Deborah enjoys birds chirping and the breeze as a reminder of what matters.
>
> 17. 27 January, 2023 Jolene showed Deborah her snake Susie, which calms her down.
>

## event_density1000 · conflict · conversation 48, question 17

When did Jolene buy her pet Seraphim?

Full C. Returned C with 10 records and 240 tokens. Route IDs [[34], [35]].

- 34. Jolene bought Seraphim about a year before January 27, 2023. Support [(5,)]. Conflicts [(26,)].

- 35. Jolene got Seraphim in 2022. Support [(5,)]. Conflicts [(26,)].

> 26. 26 June, 2023 Jolene: She bought Seraphim, a calm aquarium pet, the day before yesterday.
>
> 5. 27 January, 2023 Jolene bought Seraphim in Paris a year ago.
>
> 18. 2 March, 2023 Jolene took Seraphim to the park last Sunday; the snake was tamed and curious.
>
> 17. 2 March, 2023 Jolene did yoga and meditation last Friday to unwind.
>
> 20. 28 March, 2023 Jolene achieved a breakthrough in her engineering project on Friday.
>
> 37. 30 August, 2023 Jolene and her partner returned from a trip to Rio de Janeiro yesterday.
>
> 23. 6 June, 2023 Jolene completed her tough engineering project last month.
>
> 47. 8 September, 2023 Jolene reschedules to Friday at 5 after sorting books from her bookcase.
>
> 6. 27 January, 2023 Jolene and her partner plan to play "Walking Dead" next Saturday.
>
> 3. 23 January, 2023 19 May Jolene’s mother passed away last year.
>

## raw_all · conflict · conversation 50, question 75

What is Dave's new business venture as of 1 May, 2023?

Full C. Returned M with 5 records and 250 tokens. Route IDs [[102]].

- 102. Dave had opened a car maintenance shop by 1 May 2023. Support [(59,), (60,), (61, 77), (63, 77), (75, 77), (76, 77)]. Conflicts [(109,)].

> 88. 3 May, 2023 Calvin| Hey Dave, great to hear from you! That's awesome news about teaming up with a local garage. Super inspiring seeing you follow your passion. Congratulations on this new venture. It's impressive how far you've come since we last chatted. How's everything going?
>
> 89. 3 May, 2023 Dave| Thanks, Calvin! I'm loving this job. I get to work with awesome mechanics and share my knowledge about cars. Here's what I'm currently working on! It's a cool project, even if it's a bit challenging. 🤩
>
> 87. 3 May, 2023 Dave| Hey Calvin! Long time no talk. How's it going? Crazy news - I'm teaming up with a local garage. Take a look at what we working on together!
>
> 63. 1 May, 2023 Dave| Thanks! Appreciate the support. My dream was to open a shop and it's a step towards my other dream of working on classic cars. I love their design and engineering.
>
> 64. 1 May, 2023 Calvin| Wow, Dave! Going for it with classic cars is cool! Fulfilling your dreams is so important.
>

Relevant records outside the delivered prefix include

> 59. 1 May, 2023 Dave| Hey Calvin, long time no see! A lot's been happening since we last talked. Guess what? I finally opened my own car maintenance shop! It's so satisfying to have a spot to work on cars - it's like a dream come true! Take a look at the photo.
>
> 60. 1 May, 2023 Calvin| Wow Dave! Congrats on opening your own car maintenance shop! It looks like all your hard work and dedication paid off.
>
> 61. 1 May, 2023 Dave| Thanks, Cal! It's great to see my hard work paying off. Opening this shop was my dream, and I'm really happy to see it getting started. It was a lot of hard work, but it was worth it.
>
> 75. 1 May, 2023 Dave| I will! By the way, This is a photo of my shop. Come by sometime, if you can!
>
> 76. 1 May, 2023 Calvin| Wow, your shop looks great! I'd love to check it out sometime. What sort of cars do you work on at your shop?
>
> 77. 1 May, 2023 Dave| Thanks, Calvin! I work on all kinds of cars at the shop - from regular maintenance to full restorations of classic cars. It keeps me busy and happy!
>
> 109. 16 May, 2023 Dave| I'm so excited, I opened my car shop last week! Invited some friends over to celebrate and it's been amazing. Super stoked to share my passion and help out with folks' rides. It's been incredible so far.
>
