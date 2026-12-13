# Independent panel review 50

Read on 13 December 2026, approximately 08:30–08:33 UTC, in a single unmetered Codex review. For this pass I used only the local numbered facts and the two corresponding packets. Each decision uses evidence visible in the cited rows of that packet. The compact display printed each report date once until it changed. I looked for alternate spans and marked explicit conflict separately. Missing support and commitments without evidence of performance do not establish a completed action. An omitted detail only supports an explicit claim of non-mention if the text states that omission. No question file, original source, other state, method identity, ranking or automated judgment was consulted.

I previously judged consecutive states and small retrieved passages for history 50 in the retrieval study. A has citations on 145 of 244 claims and B on 175, including conflicts. The printed date anchors a report. It does not establish when an event happened. In A 172 the competing “May 15” makes the Friday unclear. In B 409 the text explicitly identifies Friday before the report date. In B 226's claim about the shop, the May 1 snapshot describes an operating shop whereas the later May 16 report (141) puts its opening the preceding week. I kept that discrepancy visible. A 110 and 125 deny earlier travel to Japan despite reports of visits to Tokyo. I did not treat interest in filming in Miami as proof that filming was already happening there. I distinguished an enthusiastic crowd from explicit audience singalong. Inferring shared objects across rows, identifying the precise nature of a creative project and deciding how much enthusiasm amounts to love are less certain.

The two readings share one reviewer. Prior participation in this project makes this procedural blinding, and the alternate supporting sets may be incomplete. Draft choices were manually entered in the tool session. A formatter sorted IDs in joint spans and removed exact duplicates and redundant supersets. Validation checks syntax and bounds only.

Commands from the project root

```text
date -u; wc -lc panels/{42,43,50}/{facts,A,B}.txt; head -n 3 panels/{42,43,50}/{A,B}.txt
cat panels/50/facts.txt
awk 'NR>=1 && NR<=201 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/A.txt
awk 'NR>=202 && NR<=388 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/A.txt
cat panels/50/facts.txt
awk 'NR>=1 && NR<=214 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/B.txt
awk 'NR>=215 && NR<=432 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/B.txt
awk 'NR>=433 && NR<=660 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/B.txt
awk 'NR>=661 && NR<=868 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/B.txt
awk 'NR>=869 && NR<=980 {d=$2" "$3" "$4;if (d!=prev) print "# " d;prev=d;id=$1; $1=$2=$3=$4="";sub(/^ +/,"");print id,$0}' panels/50/B.txt
cat panels/50/facts.txt
Write the manual decisions via cat > panels/50/A.labels <<'LABELS', followed by the exact lines preserved in the labels file and the LABELS delimiter.
Write the manual decisions via cat > panels/50/B.labels <<'LABELS', followed by the exact lines preserved in the labels file and the LABELS delimiter.
./run src/packet.py check 50; date -u
```

