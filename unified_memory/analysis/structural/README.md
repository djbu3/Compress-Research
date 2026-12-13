# Can a smaller representation retain the bindings?

**The strongest simple joint codec used 617.5 bytes per dialogue, including all source text. A matched source alone used 461.8 bytes.** The 155.7-byte premium [142.8, 168.5] buys exact reconstruction of the accepted change rows and all corresponding snapshots. It cannot repair a wrong interpretation. The 58 real dialogue prefixes produced 125 predicted objects and 631 object versions. These tests use the [frozen packets](../../results/packets.json.gz) with no questions or answer keys.

## Encoding cost

The [plan](PLAN.md) fixed the screens after an initial study-wide observation that the global JSON dictionary cost extra under compression. Mean packet bytes and mean of per-dialogue median times follow. Each encoding stores its own schema and codec selectors. Microseconds price one complete Brotli encoding or decoding with three timing repetitions, including data conversion. Source packets restore the original speaker and utterance strings. Change packets restore the accepted rows. The full snapshot control restores the ordered version sequence. Time excludes model inference and formatting the resulting state for a reader.

|Representation|Plain|zlib 9|Brotli 6|Write µs|Decode µs|
|---|---:|---:|---:|---:|---:|
|Source JSON|990.4|496.9|468.4|159.6|61.6|
|Source with role bits|938.6|489.2|461.8|120.7|57.5|
|Change rows JSON|836.0|276.5|258.6|114.4|51.1|
|Global table + changes JSON|598.0|300.8|288.0|116.2|59.4|
|Whole snapshots JSON|2534.3|342.5|314.4|226.0|93.4|
|Source + snapshots JSON|3525.7|752.8|705.7|286.5|113.2|
|Source + global table + changes JSON|1589.4|707.3|680.9|188.6|89.1|
|Source + flat changes JSON|1827.4|679.5|643.4|193.5|66.9|
|Source + framed changes, independent compression|1599.9|756.9|707.4|272.7|172.9|
|Source + framed changes, shared compression|1594.9|661.0|622.4|242.7|143.0|
|Source + framed changes in columns|1594.9|656.6|617.5|215.0|151.9|

**Sharing the compressor was more valuable than constructing a dictionary.** Relative to the framed row baseline with retained text, separate compression cost 85.0 extra bytes [76.4,94.2]. Column ordering saved 4.9 [2.9,6.9]. The joint JSON dictionary reduced the uncompressed representation, yet increased Brotli cost by 37.5 [33.8,41.2]. The global table groups unique strings at the expense of row locality and new integer references. This experiment measures the net effect of the serialization. It does not identify which internal compressor decisions caused it.

On the framed representation each local dictionary uses zero for a first occurrence followed by a length-prefixed UTF-8 string. Later occurrences use its one-based insertion index. Keeping a dictionary only for object names saved 1.5 bytes on average. Dictionaries for fields, values, statuses or all four columns added 4.1, 6.4, 1.0 and 5.2 bytes respectively. Copying exact value substrings from the retained source with explicit offset and length also added 6.6 [5.4,7.8]. Replacing relative source times with absolute indices added 8.5 [6.4,10.6]. Incoming citations are ordered, with all preceding support indices encoded separately. Column packing leaves every source and change unchanged, so the same decoded reader inputs can be obtained with this alternative. Its serving latency under a live reader was not measured.

The [replay](replay.csv) fed each of 1,053 turns and its associated frozen changes through six streaming codecs. All 348 final packets matched one-shot encoding exactly. Re-encoding the entire packet at every step with framed changes cost an average 6,635 bytes written per history and 246 µs per turn averaged over histories. Replaying rows extracted from the completed prefix tests the codec. It does not establish causal accuracy for an online language model.

## Did the writer produce structures that require joint reasoning?

For each object and chosen field subset, enumerate every combination of the field values observed at some point. Count it as structurally supported if one version has all specified values together. Multiple same-turn values for one field are alternatives. Unit counts are distinct combinations per object, aggregated across histories. Treating an assertion as active until superseded follows the study's snapshot semantics. Stale values and merged entities can survive under this rule. The calculation establishes fidelity to those predicted states only.

|Value representation|Fields|Present together|Accepted by independent fields|Extra from fields|Extra from pair tests|Lost with latest only|
|---|---:|---:|---:|---:|---:|---:|
|Literal|2|2,287|2,915|628|0|520|
|Literal|3|6,505|10,509|4,004|0|1,258|
|Literal plus status|2|2,649|3,872|1,223|0|882|
|Literal plus status|3|7,319|15,043|7,724|0|2,072|

Independent fields produced spurious literal pairs in 36 of 58 histories. **The prediction that checking every pair would still admit false triples failed on this sample.** Explicit version identifiers and pairwise tests gave the same existential matches. A control using only contemporaneous patches without carried attributes showed no spurious triples from the pairwise tests either. See [join counts](joins.csv), [individual objects](objects.csv) and [counterexamples to independent fields](examples.json).

### Why pairwise checks can be enough

After this negative result the [follow-up](INTERVAL_PLAN.md) tested a sufficient condition. For one object let each field-value constraint correspond to the set of version indices where it holds. If each set is a single interval, pairwise overlap guarantees a common witness. Take the largest left endpoint and smallest right endpoint. The intervals attaining those endpoints intersect, so the former cannot exceed the latter. This is the elementary one-dimensional Helly property. A singleton constraint is immediate.

The condition held for 691 of 696 literal keys individually and 794 of 798 keys with status. Of the 63 objects allowing any three compatible fields, only two exposed a triple or larger compatible set involving a recurring key under either convention. The [exhaustive check](closure.csv) enumerated maximal cliques across distinct fields. Every one of 392 literal cliques and 513 status-aware cliques had a common version, up to width 16. Every subclique inherits its witness. All 631 object prefixes passed the status-aware check too. Recurrence therefore opened a possibility that did not materialize in this panel.

A numerical control shows when the guarantee ends. For 000 → 100 → 110 → 111 → 011, each pair in 010 appears, while 010 itself never occurs. In [all binary three-field walks](walks.csv) starting at 000 with exactly one coordinate flipped at each step, none of the 40 walks of at most three edits admitted a spurious triple. Six of 81 four-edit walks and 18 of 243 five-edit walks did. A novel fourth change can therefore invalidate an index that happened to be sufficient at every earlier prefix.

### What the pair index actually costs

A [second follow-up](GRAPH_PLAN.md) stored explicit per-object keys including each status. The pair index keeps an integer mask of edges among distinct-field keys and the latest selected keys. Version incidence keeps the version times and a packed bit matrix of key membership. The run code stores start and end version indices for each maximal active interval. All three charge the source and all dictionary strings. They drop duplicate identical statements and original citation lists. The incidence and run formats retain chronology. The pair index supports only current and historical conjunction answers on these verified states.

The pair index cost 643.9 compressed bytes versus 676.4 for incidence and 681.9 for runs. Direct JSON changes under the same experiment's header cost 643.2 bytes. The pair-minus-change difference of 0.74 [−2.17,3.93] is inconclusive. With actual witness provenance, the column layout is both cheaper here and more generally usable. No learned policy was necessary. [All graph results](graph_means.csv).

## Reproduce

Run from the study root in a scratch copy. Each entry of [the contrast ledger](verdicts.csv) gives the mean paired byte difference from its named comparison, 95% percentile interval and direction. Bootstrap units are 58 whole prefixes with 10,000 draws, seed 86171. The 102 comparisons share many prefixes and controls. They include no multiple-testing correction. A saving or increase requires a corresponding interval wholly below or above zero. [All timings](times.csv) and [raw rows](packets.csv) include 4,872 complete codec checks. Additional graph checks covered 1,392 packets. Wall time for plain, zlib and Brotli screens was 0.72, 1.57 and 1.97 seconds. The full codec script including replay took 6.91 CPU seconds. The join, interval and graph checks took 0.41, 0.37 and 0.54 seconds respectively. Repeated elapsed times vary.

```bash
./run analysis/structural/screen.py
./run analysis/structural/bindings.py
./run analysis/structural/intervals.py
./run analysis/structural/graph_cost.py
./run analysis/structural/contrast.py
./run analysis/structural/test_screen.py -v
```
