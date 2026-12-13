# Frozen comparison in numbers
All rates are percentages. Each conversation contributes equal weight to the QA means. The retention panel has 18 equally weighted targets in every history. Cost columns charge each method for its own logical requests. Latencies are measured per update under load.
## Utility by question category
Categories 1 to 4 use the upstream F1 scorer. Category 5 measures abstention. Empty or truncated completions score zero. The pooled mean weights by question.

|Arm|Multi-hop|Temporal|Open|Single|1–4 macro|95% CI|1–4 pooled|5|Worst 1–4|
|---|---|---|---|---|---|---|---|---|---|
|B B1|11.69|7.99|7.67|8.70|9.12|7.56 to 10.99|9.12|96.97|conv-47 6.63|
|B B1p|9.84|11.66|5.20|10.45|10.29|8.21 to 12.41|10.19|94.09|conv-47 6.14|
|B JG|2.50|5.77|7.62|3.14|3.79|2.50 to 5.22|3.61|98.33|conv-42 1.46|
|F B1|24.99|24.57|9.00|31.67|27.71|25.96 to 29.74|27.42|89.62|conv-43 25.09|
|F JG|21.17|25.94|4.94|31.46|26.62|24.98 to 28.12|26.65|88.47|conv-48 23.06|

## Endpoint retention and reverse claim audit
The last transition has three new targets in each conversation. Historical survival uses the previously supported subset. U and X in the claim sample mean uncertain and excluded. The unsupported count is pooled over supported and unsupported first assertions. An empty denominator is NA.

|Arm|Full recovery|Partial|Conflict|Absent|Unclear|New|Prior held|Unsupported|U|X|
|---|---|---|---|---|---|---|---|---|---|---|
|B B1|11/126|50|0|65|0|1/21|10/10|3/26|2|0|
|B B1p|11/126|75|1|39|0|2/21|9/10|3/14|2|0|
|B JG|7/126|60|0|59|0|2/21|5/5|0/28|0|0|
|F B1|57/126|59|2|8|0|13/21|44/44|2/25|3|0|
|F JG|77/126|46|0|3|0|10/21|67/67|0/24|2|2|


|Arm|Temporal|Modality|Negation|Quantity|Attribution|
|---|---|---|---|---|---|
|B B1|3/51|4/43|0/3|0/5|NA|
|B B1p|3/51|5/43|0/3|0/5|NA|
|B JG|2/51|2/43|0/3|0/5|NA|
|F B1|18/51|24/43|1/3|3/5|NA|
|F JG|27/51|29/43|3/3|3/5|NA|

These overlapping flags describe the reference target. A missed flagged target can be absent for other reasons. Inspect the label and evidence in the individual audit files before diagnosing an error.
## Stored state and update failures

|Arm|Updates|End tokens|End bytes|Max tokens|Over 1k|No change|Source fallback|Lost cover¹|Malformed joint|Length stop|Audit limit|
|---|---|---|---|---|---|---|---|---|---|---|---|
|B B1|202|997.7|4,332|1000|0|156|164|NA|0|0|0|
|B B1p|202|813.1|3,835|1000|0|31|43|NA|0|0|0|
|B JG|202|986.9|3,627|1000|0|34|35|164|35|0|4|
|F B1|202|6911.6|31,102|7882|175|0|3|NA|0|2|0|
|F JG|202|14071.4|54,983|15146|192|0|182|168|14|0|19|

¹ Lossy budgeted selection in B or missing audited full cover in F, among updates with a usable matrix. Invalid joint outputs without a matrix are recorded separately. Fallback, errors and unchanged states overlap. An overrun in F is allowed. Direct methods have no matrix certificate.
## Maintenance costs

|Arm|Generation calls|Gen input|Gen output|Audit calls|Audit input|Audit output|Tokens/update|p50 s|p95 s|Unshared p95 s|
|---|---|---|---|---|---|---|---|---|---|---|
|B B1|202|406,589|215,671|0|0|0|3,080|82.60|168.64|168.65|
|B B1p|202|338,321|134,563|0|0|0|2,341|71.47|142.75|142.89|
|B JG|202|449,657|89,804|221|341,570|9,281|4,407|66.08|99.93|100.32|
|F B1|202|914,256|57,073|0|0|0|4,809|31.26|77.07|77.07|
|F JG|202|1,804,053|96,098|340|564,368|15,161|12,276|74.92|128.22|128.92|


|Arm|Signature s|Group s|Solver s|Pool s|Gen request s|Audit request s|Reused calls|Charged request p95 s|
|---|---|---|---|---|---|---|---|---|
|B B1|0.000|0.000|0.000|0.000|19,160|0|1|168.55|
|B B1p|0.000|0.000|0.000|0.000|15,976|0|6|142.65|
|B JG|0.134|0.000|3.586|0.919|11,218|2,360|8|99.88|
|F B1|0.000|0.000|0.000|0.000|7,878|0|0|77.02|
|F JG|0.200|0.000|56.523|4.139|12,688|2,896|18|127.61|

Signature, group, pool construction and solver times are local elapsed totals. Solver time includes matrix building and checking. Request seconds sum concurrent durations and cannot serve as campaign wall time. Charged p95 sums the original service durations within each update even on exact research reuse. It excludes local work and still reflects server prefix caching.
## Separate answerer costs

|Arm|Questions|Truncations or errors|Input|Output|Summed request s|1–4 abstentions|
|---|---|---|---|---|---|---|
|B B1|1,489|2|1,646,245|15,595|804|870|
|B B1p|1,489|2|1,390,981|16,132|757|796|
|B JG|1,489|0|1,629,127|12,754|1,560|1,023|
|F B1|1,489|3|10,432,385|29,138|3,153|408|
|F JG|1,489|2|21,226,289|28,344|5,527|418|

## Conversation breakdown

|Arm|Conversation|1–4|5|Recovered|End tokens|p95 s|Fallback|
|---|---|---|---|---|---|---|---|
|B B1|conv-42|7.93|93.44|2|1,000|163.0|25|
|B B1|conv-43|9.25|96.88|2|999|167.21|22|
|B B1|conv-44|7.22|100.00|1|1,000|171.05|23|
|B B1|conv-47|6.63|100.00|2|996|172.02|26|
|B B1|conv-48|8.16|100.00|1|996|171.24|24|
|B B1|conv-49|14.24|95.00|2|993|169.12|20|
|B B1|conv-50|10.38|93.48|1|1,000|165.45|24|
|B B1p|conv-42|9.23|93.44|3|996|132.28|5|
|B B1p|conv-43|9.75|93.75|0|998|145.94|11|
|B B1p|conv-44|12.78|97.14|4|959|141.31|4|
|B B1p|conv-47|6.14|97.50|1|356|132.05|3|
|B B1p|conv-48|10.39|95.83|0|932|134.26|9|
|B B1p|conv-49|15.54|87.50|3|998|146.94|11|
|B B1p|conv-50|8.16|93.48|0|453|95.12|0|
|B JG|conv-42|1.46|98.36|1|982|95.99|7|
|B JG|conv-43|2.05|100.00|0|991|110.12|6|
|B JG|conv-44|4.70|97.14|2|999|108.76|1|
|B JG|conv-47|3.74|100.00|0|986|93.13|5|
|B JG|conv-48|2.40|100.00|0|980|94.75|3|
|B JG|conv-49|7.15|95.00|1|984|88.06|5|
|B JG|conv-50|5.06|97.83|3|986|110.34|8|
|F B1|conv-42|26.21|91.80|8|6,741|56.65|1|
|F B1|conv-43|25.09|89.06|9|7,284|202.25|2|
|F B1|conv-44|31.49|91.43|8|7,882|65.28|0|
|F B1|conv-47|32.13|75.00|7|7,782|95.46|0|
|F B1|conv-48|26.11|93.75|6|7,442|61.88|0|
|F B1|conv-49|26.74|95.00|12|5,144|46.36|0|
|F B1|conv-50|26.20|91.30|7|6,106|62.21|0|
|F JG|conv-42|29.53|85.25|14|15,146|114.72|26|
|F JG|conv-43|28.61|84.38|8|14,713|137.22|27|
|F JG|conv-44|27.02|97.14|13|14,317|120.74|26|
|F JG|conv-47|25.64|77.50|10|13,635|119.22|30|
|F JG|conv-48|23.06|93.75|8|14,580|133.69|27|
|F JG|conv-49|28.28|90.00|13|12,048|130.75|22|
|F JG|conv-50|24.19|91.30|11|14,061|112.84|24|

## Paired differences with 95% intervals
First arm minus second. Quality rates use percentage points. Compare absolute levels in the tables above. The bootstrap draws 2,000 samples of whole conversations with replacement at seed 17. Intervals are descriptive with few histories, especially on development. A missing denominator excludes that conversation from the affected difference only.

|Left|Right|Metric|Pairs|Mean|Low|High|
|---|---|---|---|---|---|---|
|B B1|B B1p|qa14|7|-1.168|-3.002|0.437|
|B B1|B B1p|cat5|7|2.878|1.212|4.694|
|B B1|B B1p|retention|7|0.0|-7.143|6.349|
|B B1|B B1p|unsupported|7|-7.143|-29.762|14.286|
|B B1|B B1p|last_tokens|7|184.571|14.857|405.243|
|B B1|B B1p|cost_per_update|7|730.6|586.168|898.295|
|B B1|B B1p|p95|7|35.883|26.473|48.553|
|B B1|B JG|qa14|7|5.322|3.898|6.459|
|B B1|B JG|cat5|7|-1.362|-3.269|0.603|
|B B1|B JG|retention|7|3.175|-3.175|8.73|
|B B1|B JG|unsupported|7|11.905|3.571|22.619|
|B B1|B JG|last_tokens|7|10.857|6.714|14.714|
|B B1|B JG|cost_per_update|7|-1324.18|-1397.745|-1241.414|
|B B1|B JG|p95|7|68.278|60.782|75.751|
|B B1p|B JG|qa14|7|6.491|4.37|8.058|
|B B1p|B JG|cat5|7|-4.24|-5.762|-2.477|
|B B1p|B JG|retention|7|3.175|-3.968|9.524|
|B B1p|B JG|unsupported|7|19.048|4.762|35.714|
|B B1p|B JG|last_tokens|7|-173.714|-392.714|-4.429|
|B B1p|B JG|cost_per_update|7|-2054.78|-2234.819|-1860.568|
|B B1p|B JG|p95|7|32.395|14.45|45.363|
|F B1|F JG|qa14|7|1.092|-1.42|3.782|
|F B1|F JG|cat5|7|1.147|-1.972|4.016|
|F B1|F JG|retention|7|-15.873|-24.603|-6.349|
|F B1|F JG|unsupported|7|9.524|0.0|19.048|
|F B1|F JG|last_tokens|7|-7159.857|-7764.286|-6567.293|
|F B1|F JG|cost_per_update|7|-7452.709|-7833.711|-7004.77|
|F B1|F JG|p95|7|-39.871|-68.085|-2.739|

