# Independent text review of panel 44

One AI reviewer read all 234 claims, A lines 1–406 and B lines 1–941 on 2026-12-13 UTC. I treated each displayed memory independently. I had earlier seen other representations of conversation 44 in a separate reliability campaign. I did not access prior labels, retrieval ranks, methods, source questions, keys or original dialogue in this reading. The prior exposure and single reviewer limit independence.

Dates at line starts are report dates. A report of adoption can establish that the speaker made a report that month. The timing of adoption itself requires support such as an event-relative date. I left facts unsupported when details only partially matched. A different speaker's experience, an omitted detail or the possibility of multiple incidents was insufficient for an explicit contradiction. The text has conflicting embedded dates and names. I relied on the prescribed report anchors for relative language and avoided assigning an event date based solely on report month. Activities with pets, singular names and locations sometimes require interpreting adjacent rows together. Alternate evidence paths are best effort.

Commands from the project root included

```bash
wc -lc panels/44/{facts,A,B}.txt
cat panels/44/facts.txt
head -n140 panels/44/A.txt
sed -n '141,280p' panels/44/A.txt
sed -n '281,406p' panels/44/A.txt
head -n 18 panels/44/B.txt
```

I read B using this command for ranges 1–245, 246–485, 486–724 and 725–941, substituting the corresponding bounds each time. It preserves all body text and line numbers while showing a repeated date once per block.

```bash
awk 'NR>=1 && NR<=245 {d=$2" "$3" "$4; if (d!=prev){print "REPORTED",d;prev=d} sub(/^[0-9]+ [0-9]+ [A-Za-z]+, 2023 /,""); print NR,$0}' panels/44/B.txt
./run src/packet.py check 44
```

The labels were manually authored in blocks, then sorted and consolidated by claim number. The validator accepted 146 populated claims for A and 189 for B. These counts include explicit conflict annotations. They are coverage of the label files, not semantic scores.
