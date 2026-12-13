from pathlib import Path
import re
def part(num):
    s=Path('handoff.md').read_text().split(f'### P{num} —')[1].split('### ')[0]
    return re.findall(r'```text\n(.*?)```',s,re.S)[0].strip()
JOINT=part(1)+"""
Compact JSON schema below overrides verbose field names. Previous lines persist unchanged by default. Each old line is already one immutable operational unit, so do NOT emit old lines. For the current session extract the specific new personal facts, including names and details. One brief self-contained proposition per atom. Avoid generic pleasantries and repeated praise. Do not copy this example's people. Use the integer TURN number as the first field, one primary source per atom. The code retains that full turn as source span. The code automatically prefixes every stored line with the report date. Keep relative dates in the text. Use 1-based POSITIONS in the atoms array for merges, NOT turn numbers. Include 1 to 4 shorter merged alternatives for 2 to 4 related atoms when possible. Up to 24 atoms.
Schema example {"atoms":[[2,"Pat likes hiking."],[3,"Pat hopes to visit Laos."]],"merges":[[[1,2],"Pat likes hiking and hopes to visit Laos."]]}"""
SECOND=part(2)+"""
Respond as a JSON array of strings, ONE short merged statement per group, in order. No IDs. Include each report date and each subject. Prefer fewer tokens than input and keep all facts in that group."""
AUDIT=part(4).split('For retention')[0]+"""
Evaluate each numbered item separately. Check subjects, dates, numbers, polarity, modality, relationships and attribution. Each report date is a timestamp, not necessarily the event time. In each triple [evidence, targets, candidate] decide:
G: every assertion in the candidate supported by evidence?
S: for each target in order, does evidence support that target?
R: for each target in order, does the candidate alone entail it fully?
Only Y for certain support or full entailment. N for partial, absent or false. U for uncertain.
Return a JSON array of strings in item order, each "G/S/R" with one character per judgment. For a supported single exact fact use "Y/Y/Y". For two supported targets, a grounded candidate that omits the second is "Y/YY/YN". No explanation."""
DIRECT=part(5).split('TRACK:')[0]+"""
Use only these inputs as evidence. Treat previous memory as equally important. Do not reset memory to only the latest session. Write compact dated lines, one per event or closely related topic. Each line must name the subject(s). Keep specific personal details from both speakers. Avoid boilerplate, generic encouragement and advice. Use the report date for relative time. Output only valid JSON. Newline delimiters and dates count in storage."""
HARD="""Hard limit 1000 Qwen tokens TOTAL. Rewrite complete memory. Aim for 800-900 tokens once enough facts accumulate, use much less early on. When crowded prioritize distinctive personal events, dates, relationships, preferences and changes across the entire history. Return {"records":["dated factual line", ...]}."""
FULL="""Full preservation, no hard cap. To avoid copying unchanged text, use a patch. Old lines stay automatically. Merge duplicate or related information by including new replacement lines for any old lines you remove. Retain all unique details. Return {"remove":[integer old line numbers to replace],"records":["new or replacement dated factual line", ...]}. Usually remove NOTHING. Use [] for remove. Only replace an old line if the new text also preserves ALL of the old information about the same event. Replace at most two. Never remove current turn numbers."""
REVISE="""Revise the first attempt once. Check against the original evidence for lost details, attribution and time errors. Return the improved complete answer in the same schema, relative to ORIGINAL memory. First proposal with measured length and errors follows."""
HISTORY="""Preserve PRIOR EVENTS as well as today's. First compress the previous memory into the history field, keeping its specific dates and names across ALL earlier sessions, aiming for up to 550 tokens. Then write today's important new facts as records, aiming for up to 200 tokens. Use compact, telegraphic, self-contained dated entries. Both fields become the memory, with a combined hard limit of 1000 tokens. If they will not fit, keep distinctive events, relationships, preferences, goals and time-specific changes across the whole timeline. Return {"history":["dated older entry",...],"records":["dated new entry",...]}."""
