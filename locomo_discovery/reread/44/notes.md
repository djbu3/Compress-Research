# Separate retrieval evidence audit for 44

I read all 38 cards in order on 13 December 2026 in one offline Codex pass. I used only the numbered card, its NEED expression and the passages printed with that card. No scores, methods, rankings, sources, other panels or other readers' labels informed the pass. I had worked on this conversation in an earlier retrieval project including memory review, evidence checks and consecutive states. Blinding therefore applies to this packet's identities and prior judgments. Text format can suggest how a passage was produced. Repeated claims across cards and a single reviewer are limits.

I required one complete route with all its premises. An absent name or missing event date usually produces M. It does not establish that the event never happened. I kept reporting dates separate from event dates. I recorded E on 19, M on 19 and C on none. None of the incomplete items clearly asserted a conflicting fact.

Borderline decisions

- Card 2 gives four personalities and four “fur babies” with no clear species. I withheld full support. Card 22 additionally describes excited tail wagging at the pet salon. I accepted that as ordinary contextual evidence for dogs. The distinction is inferential and sensitive to how strictly one requires the species to be explicit.
- In 38, Audrey calls her pets “fur kids” and shares a photo of her dogs after grooming. I accepted her use of a family term as evidence of treating the dogs as family. A stricter literal reading could withhold this.
- Cards 13, 17 and 23 mention three names without Pixie. I did not infer the missing fourth name. In 15 the visible question about pets in March lacks the reply. A November adoption cannot resolve March ownership.
- Card 35 explicitly states a preference for a smaller dog in an apartment. A later breed mention cannot by itself contradict that preference. In 31 Audrey reports never fishing while Andrew reports his trip with his girlfriend.

Commands from the project root

```text
wc -lc reread/44/cards.txt; head -30 reread/44/cards.txt
sed -n '26,170p' reread/44/cards.txt
sed -n '168,320p' reread/44/cards.txt
cat > reread/44/labels.txt <<'LABELS'
M M E E E M M M E E
M E M M M M M M M E
E E M E E M M E E E
E M M E E M E E
LABELS
python3 -c "import pathlib,re,collections; d=pathlib.Path('reread/44'); c=re.findall(r'^#([0-9]+)\\.',(d/'cards.txt').read_text(),re.M); s=(d/'labels.txt').read_text().split(); assert list(map(int,c))==list(range(1,len(s)+1)) and all(x in ('E','C','M') for x in s); print(len(c),collections.Counter(s))"
```
