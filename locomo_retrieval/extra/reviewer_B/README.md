# Development packet reading by Codex reviewer B

I read each local numbered claim list and all 39 assigned lettered memories. A single unmetered Codex pass with spot checks ran on 13 December 2026 between 03:51:36 and 03:58:01 UTC. No separate inference calls or human adjudication. I made 2,232 claim-by-memory decisions, of which 1,022 had evidence of support or conflict. The three validation results were 551/1,296 on conv-30_19, 280/576 on conv-30_3 and 191/360 on conv-41_3.

I used the same general procedure as the extended reading. No method keys, rankings, original sources or predictions were consulted during labeling. Earlier in this project I worked on the pilot including the manual ledger on conversation 41, local candidate review, and ablation reporting. I have seen development artifacts for both histories. I read 30 through session 19 before reading the three-session prefix, so I knew some of the story already. This limits independence. Different packet styles can suggest the method. I carried over some span notes for verbatim passages after reading both copies. Each citation is to the current packet. I never used a different packet to supply missing evidence.

Date prefixes are report dates. I used explicit date references and relative times for events, and used the reporting date for what a participant said or agreed in the conversation. With a clear event date inside the narrative, I treated a different date for that same event as incompatible. Adjoining statements about job loss and a new business could be insufficient to establish cause. Considering a material does not establish that it was chosen. I required evidence of the temporary job and its purpose plus no job type in the packet for the claim about the unspecified job. I credited a foil if the text supported it, including the repeated claim that Gina received a dance trophy.

In the pilot, a plan to attend taekwondo by itself does not establish past participation. “Continue with taekwondo training” indicates earlier training. A shared picture without a clear photographer can be insufficient to establish a visit. I treated the donation of a specific old car to a different recipient as incompatible with the claimed luxury-store donation. Local political work alone leaves any international agenda unknown. I accepted normal conversational implication where supported by the cited rows. These choices are interpretive and near-equivalent spans may remain unmarked.

The scripts display packets, show missed claims, and compile handwritten span notes. Commas on the left apply the same evidence to multiple claims. On the right, commas separate alternatives, plus signs join required records, an exclamation mark indicates conflict and a minus sign removes a draft span. The command log includes the drafting process. Avoid appending the drafts again over existing files. Rebuild the final labels as follows.

```bash
cd ~/locomo_retrieval/extra
python3 reviewer_B/table.py 30_19 write
python3 reviewer_B/table.py 30_3 write
python3 reviewer_B/table.py 41_3 write
cd ..
python3 extra.py check conv-30_19 conv-30_3 conv-41_3
```
