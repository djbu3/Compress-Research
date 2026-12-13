# Complete development histories in numbers
All rates are percentages. Each conversation contributes equal weight to the QA means. The retention panel has 18 equally weighted targets in every history. Cost columns charge each method for its own logical requests. Latencies are measured per update under load.
## Utility by question category
Categories 1 to 4 use the upstream F1 scorer. Category 5 measures abstention. Empty or truncated completions score zero. The pooled mean weights by question.

|Arm|Multi-hop|Temporal|Open|Single|1–4 macro|95% CI|1–4 pooled|5|Worst 1–4|
|---|---|---|---|---|---|---|---|---|---|
|B B1|14.98|6.61|7.66|10.35|9.58|8.22 to 10.93|9.99|98.94|conv-30 8.22|
|B B1p|18.73|4.96|5.22|7.72|8.61|7.60 to 9.62|8.30|96.81|conv-26 7.60|
|B B1s|15.30|8.81|4.48|5.69|7.78|6.21 to 9.35|8.26|100.00|conv-30 6.21|
|B JG|8.66|13.02|8.30|4.49|7.71|6.59 to 8.84|7.37|98.94|conv-26 6.59|
|B JS|8.25|11.46|5.22|6.01|8.03|5.35 to 10.71|7.21|100.00|conv-26 5.35|
|F B1|24.25|30.70|7.28|24.74|25.02|24.71 to 25.32|24.92|97.87|conv-26 24.71|
|F JG|25.02|46.11|7.34|25.94|31.29|23.54 to 39.04|28.92|92.64|conv-26 23.54|
|F JS|17.34|50.36|7.34|25.19|30.91|23.19 to 38.63|28.56|95.79|conv-26 23.19|

## Endpoint retention and reverse claim audit
The last transition has three new targets in each conversation. Historical survival uses the previously supported subset. U and X in the claim sample mean uncertain and excluded. The unsupported count is pooled over supported and unsupported first assertions. An empty denominator is NA.

|Arm|Full recovery|Partial|Conflict|Absent|Unclear|New|Prior held|Unsupported|U|X|
|---|---|---|---|---|---|---|---|---|---|---|
|B B1|6/36|14|0|16|0|2/6|4/4|1/7|0|1|
|B B1p|2/36|22|0|12|0|2/6|NA|1/3|1|0|
|B B1s|2/36|22|0|12|0|1/6|1/2|1/8|0|0|
|B JG|3/36|15|0|18|0|3/6|NA|0/8|0|0|
|B JS|4/36|14|0|18|0|3/6|1/1|0/7|0|1|
|F B1|25/36|9|0|2|0|5/6|20/20|0/8|0|0|
|F JG|25/36|8|1|2|0|2/6|23/23|0/8|0|0|
|F JS|26/36|8|1|1|0|3/6|23/23|0/8|0|0|


|Arm|Temporal|Modality|Negation|Quantity|Attribution|
|---|---|---|---|---|---|
|B B1|2/12|2/13|NA|2/3|NA|
|B B1p|0/12|1/13|NA|0/3|NA|
|B B1s|0/12|1/13|NA|0/3|NA|
|B JG|1/12|1/13|NA|0/3|NA|
|B JS|2/12|0/13|NA|0/3|NA|
|F B1|7/12|8/13|NA|2/3|NA|
|F JG|6/12|9/13|NA|2/3|NA|
|F JS|7/12|9/13|NA|2/3|NA|

These overlapping flags describe the reference target. A missed flagged target can be absent for other reasons. Inspect the label and evidence in the individual audit files before diagnosing an error.
## Stored state and update failures

|Arm|Updates|End tokens|End bytes|Max tokens|Over 1k|No change|Source fallback|Lost cover¹|Malformed joint|Length stop|Audit limit|
|---|---|---|---|---|---|---|---|---|---|---|---|
|B B1|38|995.5|4,179|1000|0|27|30|NA|0|13|0|
|B B1p|38|689.0|3,437|994|0|0|1|NA|0|0|0|
|B B1s|38|834.0|3,423|999|0|24|27|NA|0|3|0|
|B JG|38|996.5|3,822|1000|0|11|11|27|11|0|1|
|B JS|38|994.5|3,852|1000|0|7|8|30|8|0|1|
|F B1|38|8042.5|31,082|11453|32|0|5|NA|0|4|0|
|F JG|38|9882.0|39,060|10469|34|0|35|30|5|0|5|
|F JS|38|9787.0|38,816|10340|34|0|34|29|5|0|5|

¹ Lossy budgeted selection in B or missing audited full cover in F, among updates with a usable matrix. Invalid joint outputs without a matrix are recorded separately. Fallback, errors and unchanged states overlap. An overrun in F is allowed. Direct methods have no matrix certificate.
## Maintenance costs

|Arm|Generation calls|Gen input|Gen output|Audit calls|Audit input|Audit output|Tokens/update|p50 s|p95 s|Unshared p95 s|
|---|---|---|---|---|---|---|---|---|---|---|
|B B1|38|75,263|45,156|0|0|0|3,169|47.38|95.14|95.14|
|B B1p|38|57,982|20,220|0|0|0|2,058|25.60|61.00|61.00|
|B B1s|38|71,826|32,910|0|0|0|2,756|38.24|81.46|81.46|
|B JG|38|82,517|18,583|39|59,707|1,611|4,274|26.12|36.80|37.02|
|B JS|38|82,533|18,293|48|72,992|1,938|4,625|25.58|41.52|42.27|
|F B1|38|199,041|20,941|0|0|0|5,789|16.47|91.93|91.93|
|F JG|38|242,007|19,102|62|105,920|2,848|9,734|27.76|47.71|53.40|
|F JS|38|241,634|19,139|63|106,641|2,879|9,745|28.58|47.89|51.19|


|Arm|Signature s|Group s|Solver s|Pool s|Gen request s|Audit request s|Reused calls|Charged request p95 s|
|---|---|---|---|---|---|---|---|---|
|B B1|0.000|0.000|0.000|0.000|2,062|0|0|95.11|
|B B1p|0.000|0.000|0.000|0.000|1,029|0|0|60.99|
|B B1s|0.000|0.000|0.000|0.000|1,601|0|0|81.38|
|B JG|0.021|0.000|0.613|0.169|913|85|4|36.77|
|B JS|0.034|0.000|2.156|0.171|899|104|24|41.44|
|F B1|0.000|0.000|0.000|0.000|1,070|0|0|91.91|
|F JG|0.043|0.000|7.210|0.851|963|151|23|47.31|
|F JS|0.042|0.000|6.639|0.884|965|154|66|47.65|

Signature, group, pool construction and solver times are local elapsed totals. Solver time includes matrix building and checking. Request seconds sum concurrent durations and cannot serve as campaign wall time. Charged p95 sums the original service durations within each update even on exact research reuse. It excludes local work and still reflects server prefix caching.
## Separate answerer costs

|Arm|Questions|Truncations or errors|Input|Output|Summed request s|1–4 abstentions|
|---|---|---|---|---|---|---|
|B B1|304|4|335,066|3,418|161|160|
|B B1p|304|8|215,628|3,706|156|155|
|B B1s|304|7|299,553|3,422|154|161|
|B JG|304|1|334,618|2,750|199|189|
|B JS|304|3|334,668|2,836|202|183|
|F B1|304|28|2,156,344|5,637|689|77|
|F JG|304|32|3,091,317|5,702|747|72|
|F JS|304|29|3,059,241|5,684|2,032|72|

## Conversation breakdown

|Arm|Conversation|1–4|5|Recovered|End tokens|p95 s|Fallback|
|---|---|---|---|---|---|---|---|
|B B1|conv-26|10.93|97.87|3|1,000|81.71|15|
|B B1|conv-30|8.22|100.00|3|991|100.66|15|
|B B1p|conv-26|7.60|93.62|1|413|52.49|0|
|B B1p|conv-30|9.62|100.00|1|965|60.78|1|
|B B1s|conv-26|9.35|100.00|1|983|66.7|14|
|B B1s|conv-30|6.21|100.00|1|685|83.88|13|
|B JG|conv-26|6.59|97.87|2|993|39.28|5|
|B JG|conv-30|8.84|100.00|1|1,000|33.16|6|
|B JS|conv-26|5.35|100.00|3|998|42.82|3|
|B JS|conv-30|10.71|100.00|1|991|32.7|5|
|F B1|conv-26|24.71|95.74|9|4,632|22.54|0|
|F B1|conv-30|25.32|100.00|16|11,453|107.85|5|
|F JG|conv-26|23.54|93.62|12|10,469|48.11|19|
|F JG|conv-30|39.04|91.67|13|9,295|42.51|16|
|F JS|conv-26|23.19|95.74|12|10,340|48.1|18|
|F JS|conv-30|38.63|95.83|14|9,234|42.08|16|

## Paired differences with 95% intervals
First arm minus second. Quality rates use percentage points. Compare absolute levels in the tables above. The bootstrap draws 2,000 samples of whole conversations with replacement at seed 17. Intervals are descriptive with few histories, especially on development. A missing denominator excludes that conversation from the affected difference only.

|Left|Right|Metric|Pairs|Mean|Low|High|
|---|---|---|---|---|---|---|
|B B1|B B1p|qa14|2|0.966|-1.402|3.334|
|B B1|B B1p|cat5|2|2.128|0.0|4.255|
|B B1|B B1p|retention|2|11.111|11.111|11.111|
|B B1|B B1p|unsupported|2|-8.333|-50.0|33.333|
|B B1|B B1p|last_tokens|2|306.5|26.0|587.0|
|B B1|B B1p|cost_per_update|2|1110.974|1082.053|1139.895|
|B B1|B B1p|p95|2|34.55|29.224|39.876|
|B B1|B B1s|qa14|2|1.795|1.579|2.01|
|B B1|B B1s|cat5|2|-1.064|-2.128|0.0|
|B B1|B B1s|retention|2|11.111|11.111|11.111|
|B B1|B B1s|unsupported|2|4.167|-25.0|33.333|
|B B1|B B1s|last_tokens|2|161.5|17.0|306.0|
|B B1|B B1s|cost_per_update|2|412.711|411.263|414.158|
|B B1|B B1s|p95|2|15.895|15.012|16.778|
|B B1|B JG|qa14|2|1.862|-0.618|4.342|
|B B1|B JG|cat5|2|0.0|0.0|0.0|
|B B1|B JG|retention|2|8.333|5.556|11.111|
|B B1|B JG|unsupported|2|16.667|0.0|33.333|
|B B1|B JG|last_tokens|2|-1.0|-9.0|7.0|
|B B1|B JG|cost_per_update|2|-1105.237|-1411.105|-799.368|
|B B1|B JG|p95|2|54.965|42.431|67.5|
|B B1|B JS|qa14|2|1.549|-2.487|5.586|
|B B1|B JS|cat5|2|-1.064|-2.128|0.0|
|B B1|B JS|retention|2|5.556|0.0|11.111|
|B B1|B JS|unsupported|2|16.667|0.0|33.333|
|B B1|B JS|last_tokens|2|1.0|0.0|2.0|
|B B1|B JS|cost_per_update|2|-1456.237|-1899.474|-1013.0|
|B B1|B JS|p95|2|53.422|38.889|67.954|
|B B1p|B B1s|qa14|2|0.829|-1.755|3.412|
|B B1p|B B1s|cat5|2|-3.191|-6.383|0.0|
|B B1p|B B1s|retention|2|0.0|0.0|0.0|
|B B1p|B B1s|unsupported|2|12.5|0.0|25.0|
|B B1p|B B1s|last_tokens|2|-145.0|-570.0|280.0|
|B B1p|B B1s|cost_per_update|2|-698.263|-725.737|-670.789|
|B B1p|B B1s|p95|2|-18.655|-23.098|-14.212|
|B B1p|B JG|qa14|2|0.896|0.784|1.008|
|B B1p|B JG|cat5|2|-2.128|-4.255|0.0|
|B B1p|B JG|retention|2|-2.778|-5.556|0.0|
|B B1p|B JG|unsupported|2|25.0|0.0|50.0|
|B B1p|B JG|last_tokens|2|-307.5|-580.0|-35.0|
|B B1p|B JG|cost_per_update|2|-2216.211|-2551.0|-1881.421|
|B B1p|B JG|p95|2|20.416|13.208|27.624|
|B B1p|B JS|qa14|2|0.583|-1.085|2.252|
|B B1p|B JS|cat5|2|-3.191|-6.383|0.0|
|B B1p|B JS|retention|2|-5.556|-11.111|0.0|
|B B1p|B JS|unsupported|2|25.0|0.0|50.0|
|B B1p|B JS|last_tokens|2|-305.5|-585.0|-26.0|
|B B1p|B JS|cost_per_update|2|-2567.211|-3039.368|-2095.053|
|B B1p|B JS|p95|2|18.872|9.666|28.079|
|B B1s|B JG|qa14|2|0.068|-2.628|2.763|
|B B1s|B JG|cat5|2|1.064|0.0|2.128|
|B B1s|B JG|retention|2|-2.778|-5.556|0.0|
|B B1s|B JG|unsupported|2|12.5|0.0|25.0|
|B B1s|B JG|last_tokens|2|-162.5|-315.0|-10.0|
|B B1s|B JG|cost_per_update|2|-1517.947|-1825.263|-1210.632|
|B B1s|B JG|p95|2|39.071|27.419|50.722|
|B B1s|B JS|qa14|2|-0.245|-4.498|4.007|
|B B1s|B JS|cat5|2|0.0|0.0|0.0|
|B B1s|B JS|retention|2|-5.556|-11.111|0.0|
|B B1s|B JS|unsupported|2|12.5|0.0|25.0|
|B B1s|B JS|last_tokens|2|-160.5|-306.0|-15.0|
|B B1s|B JS|cost_per_update|2|-1868.947|-2313.632|-1424.263|
|B B1s|B JS|p95|2|37.527|23.877|51.177|
|B JG|B JS|qa14|2|-0.313|-1.87|1.244|
|B JG|B JS|cat5|2|-1.064|-2.128|0.0|
|B JG|B JS|retention|2|-2.778|-5.556|0.0|
|B JG|B JS|unsupported|2|0.0|0.0|0.0|
|B JG|B JS|last_tokens|2|2.0|-5.0|9.0|
|B JG|B JS|cost_per_update|2|-351.0|-488.368|-213.632|
|B JG|B JS|p95|2|-1.544|-3.542|0.455|
|F B1|F JG|qa14|2|-6.268|-13.711|1.174|
|F B1|F JG|cat5|2|5.23|2.128|8.333|
|F B1|F JG|retention|2|0.0|-16.667|16.667|
|F B1|F JG|unsupported|2|0.0|0.0|0.0|
|F B1|F JG|last_tokens|2|-1839.5|-5837.0|2158.0|
|F B1|F JG|cost_per_update|2|-3944.605|-6703.474|-1185.737|
|F B1|F JG|p95|2|19.887|-25.567|65.341|
|F B1|F JS|qa14|2|-5.894|-13.309|1.521|
|F B1|F JS|cat5|2|2.083|0.0|4.167|
|F B1|F JS|retention|2|-2.778|-16.667|11.111|
|F B1|F JS|unsupported|2|0.0|0.0|0.0|
|F B1|F JS|last_tokens|2|-1744.5|-5708.0|2219.0|
|F B1|F JS|cost_per_update|2|-3955.553|-6744.632|-1166.474|
|F B1|F JS|p95|2|20.107|-25.561|65.774|
|F JG|F JS|qa14|2|0.374|0.347|0.402|
|F JG|F JS|cat5|2|-3.147|-4.167|-2.128|
|F JG|F JS|retention|2|-2.778|-5.556|0.0|
|F JG|F JS|unsupported|2|0.0|0.0|0.0|
|F JG|F JS|last_tokens|2|95.0|61.0|129.0|
|F JG|F JS|cost_per_update|2|-10.947|-41.158|19.263|
|F JG|F JS|p95|2|0.22|0.006|0.434|

