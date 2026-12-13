# Independent readings for histories 47, 48 and 49

On 13 December 2026 I read 90 cards in order in a single unmetered Codex pass. I evaluated each NEED expression independently using only the visible passages in that card. One complete uncontested route suffices for E. I used M if an essential premise was missing or unclear and reserved C for an explicitly incompatible assertion that ruled out support. I took dates as reporting dates and used relative expressions only when their interpretation was sufficiently clear. I did not infer an unseen exchange between displayed rows.

I previously authored evidence references for these three histories in a separate retrieval project. I also previously read memories for 47 and 48 and some retrieved passages for 49. That prior exposure limits independence. I did not access those materials, keys, rankings, results or other reviewers' decisions in this pass. Prose style and repetition can reveal clues even in unlabeled cards. No automated score or other model call was used. The count check below verifies ordering, cardinality and alphabet.

| History | E | M | C |
|---|---:|---:|---:|
| 47 | 12 | 18 | 0 |
| 48 | 22 | 8 | 0 |
| 49 | 15 | 15 | 0 |

## Judgments sensitive to the threshold

- In 47, cards 2 and 21 do not establish that the chess activity had just started. Card 28 establishes recency of starting but lacks Tuesday for the win. In 5 and 20 tutorial use leaves watching versus reading ambiguous. In 8 the class and James's plans are insufficient to confirm his enrollment. I accepted 25 because the application is accessible by smartphone and the same software is used for reports. I did not require a native app. In 16 and 29 a later report of adoption gives no competing event date.
- In 48, card 1 contains two potential anchors for “last year,” making 2022 unclear. Card 4 omits who would teach. In 7 a recommendation does not establish personal listening. In 17 the favorite track and album are present but the specific practice associated with Savana is ambiguous. I accepted 13 based on the explicit links between family values, helping others and intended engineering projects. In 21 I treated proposing the idea as the reported speech act. Cards 23 and 30 omit the game's requested qualities.
- In 49, card 8 raises an ordering issue. The embedded 15th and the reporting date of 31 December put “last Friday” on opposite sides of the 17 December report of a hiatus. I withheld the claim of resumption. Card 11 has a clear sequence. In 17 consumption and cravings leave enjoyment uncertain. Card 19 omits the scale of the reunion. In 22, relaxation on the trip and the presence of the cabin are clear, but the cabin's contribution to relaxation is uncertain. In 23 Evan directly gives the reasons he experienced the trip as a retreat. In 27 the statement of Evan's belief leaves open whether he conveyed it to Sam.

## Commands from the project root

```text
wc -cl extension/{47,48,49}.txt; cat extension/47.txt
cat extension/48.txt
cat extension/49.txt
cat > extension/47.labels <<'LABELS'
E M M M M E M M M M
M E M E E E M M E M
M M E E E M E M E M
LABELS
cat > extension/48.labels <<'LABELS'
M E E M M E M E E E
M E E E E E M E E E
E E M E E E E E E M
LABELS
cat > extension/49.labels <<'LABELS'
E E E E M M M M M E
E E E M E E M M M E
M M E M M E M M E E
LABELS
```
