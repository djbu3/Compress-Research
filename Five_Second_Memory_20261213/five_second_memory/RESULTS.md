# Complete results on the held-out histories

All values are measured. The [frozen comparison](FINAL-LOCK.md) used one pass over 24 histories, 960 questions. A second task used 160 matched pairs. The same 24 graphs appear in both tasks. Standard delivery is history-macro complete support in a prefix. Every category contributes ten questions per history. Dates and status must match. Storage has no cap. See [the archive guide](README.md) and [commands](COMMANDS.md).

## All synthetic systems

Percentages. **pres** counts unique propositions, **full** counts complete evidence sets in storage, **oracle** is the exact best feasible fraction at 80 with offline answer-support knowledge. The four category columns use 80 tokens. **frac** is the best fractional coverage of any sufficient path at 80. All retained results are in [the summary](tables/hidden.csv), [per-history means](tables/hidden_by_history.csv) and compressed per-question traces inside scores/hidden.

|System|pres|full|oracle|b80|one|multi|time|open|frac|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|posterior:linear-list|100.00|100.00|100.00|73.96|100.00|32.50|87.50|75.83|82.99|
|posterior:linear-mass|100.00|100.00|100.00|73.85|100.00|32.08|87.50|75.83|84.22|
|net:marginal|100.00|100.00|100.00|70.42|100.00|29.17|76.67|75.83|83.33|
|posterior:linear-greedy|100.00|100.00|100.00|69.06|100.00|27.08|73.75|75.42|72.27|
|posterior:linear-exact|100.00|100.00|100.00|68.44|90.83|26.67|80.83|75.42|71.49|
|posterior:hidden-exact|100.00|100.00|100.00|63.96|73.75|32.50|82.92|66.67|67.93|
|posterior:hidden-list|100.00|100.00|100.00|61.87|65.42|32.50|82.92|66.67|69.86|
|posterior:hidden-guard|100.00|100.00|100.00|61.87|65.42|32.50|82.92|66.67|69.86|
|net:linear|100.00|100.00|100.00|56.98|48.33|27.08|76.67|75.83|60.54|
|posterior:hidden-bits|100.00|100.00|100.00|55.21|48.33|32.50|76.67|63.33|58.91|
|posterior:hidden-blind|100.00|100.00|100.00|55.21|48.33|32.50|76.67|63.33|58.91|
|net:hidden|100.00|100.00|100.00|55.21|48.33|32.50|76.67|63.33|58.91|
|net:deep|100.00|100.00|100.00|53.12|49.58|20.00|76.67|66.25|57.64|
|net:hard|100.00|100.00|100.00|53.12|48.33|27.08|76.67|60.42|57.90|
|net:joint|100.00|100.00|100.00|51.56|48.33|17.08|76.67|64.17|56.39|
|net:phrase|100.00|100.00|100.00|50.94|48.33|9.17|76.67|69.58|56.63|
|net:nn|100.00|100.00|100.00|44.58|48.33|2.08|76.67|51.25|53.30|
|net:grammar|100.00|100.00|100.00|43.12|27.92|17.92|76.67|50.00|49.97|
|route:defer|100.00|100.00|100.00|33.65|34.17|0.00|67.92|32.50|44.05|
|route:clock|100.00|100.00|100.00|29.48|34.17|0.00|51.25|32.50|39.91|
|route:hops|100.00|100.00|100.00|29.06|34.17|0.00|49.58|32.50|42.19|
|stem|100.00|100.00|100.00|26.77|34.17|0.00|49.58|23.33|38.73|
|net:schema|100.00|100.00|100.00|25.73|12.08|0.00|76.67|14.17|37.45|
|route:swap|100.00|100.00|100.00|25.31|34.17|0.00|43.75|23.33|37.22|
|bigram|100.00|100.00|100.00|23.96|34.17|0.00|38.33|23.33|36.25|
|content|100.00|100.00|100.00|21.77|32.50|0.00|32.08|22.50|35.31|
|bridge:capital|100.00|100.00|100.00|20.83|32.50|0.00|28.33|22.50|34.20|
|pack:typedday|100.00|100.00|100.00|16.35|30.00|0.00|21.25|14.17|34.34|
|bridge:outside|100.00|100.00|100.00|14.17|20.42|1.67|15.00|19.58|27.78|
|knap|100.00|100.00|100.00|14.06|17.50|0.00|16.67|22.08|27.10|
|mmr_0.5|100.00|100.00|100.00|12.50|32.50|0.00|0.83|16.67|26.23|
|neighbor_2|100.00|100.00|100.00|10.83|12.08|2.08|13.33|15.83|24.74|
|bm25|100.00|100.00|100.00|10.31|12.08|0.00|15.00|14.17|26.06|
|pack:column|100.00|100.00|100.00|10.31|12.08|0.00|15.00|14.17|26.06|
|base:raw|100.00|100.00|100.00|10.00|12.08|0.00|14.17|13.75|25.24|
|pack:split|100.00|100.00|100.00|9.48|16.25|0.00|14.58|7.08|23.68|
|prf_5_0.2|100.00|100.00|100.00|8.96|5.42|0.00|15.83|14.58|23.99|
|base:latest|68.49|64.06|64.06|8.75|20.00|0.00|0.00|15.00|23.85|
|cover|100.00|100.00|100.00|8.65|9.17|0.83|8.33|16.25|20.75|
|pack:typed|100.00|100.00|100.00|7.60|9.17|0.00|11.25|10.00|24.17|
|pack:event|100.00|100.00|65.83|7.40|13.33|0.00|9.17|7.08|21.37|
|tfidf|100.00|100.00|100.00|6.25|2.50|0.00|20.83|1.67|21.04|
|lookup|100.00|100.00|100.00|5.94|17.08|0.00|0.83|5.83|13.84|
|ppr|100.00|100.00|100.00|5.83|8.75|0.00|3.75|10.83|22.74|
|pair|100.00|100.00|100.00|5.73|15.42|0.42|3.75|3.33|16.35|
|random|100.00|100.00|100.00|0.31|0.42|0.00|0.00|0.83|1.89|

## Delivery across budgets

Percentages for prefixes at four token cutoffs and five record cutoffs. Each system emits one order. The optimization baselines use an 80-token objective at all cutoffs.

|System|b48|b80|b128|b256|k1|k3|k5|k10|k20|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|posterior:linear-list|52.08|73.96|86.04|87.92|20.94|73.96|86.04|87.92|88.54|
|posterior:linear-mass|46.25|73.85|86.04|87.92|20.94|73.85|86.04|87.92|88.54|
|net:marginal|46.25|70.42|86.04|90.52|18.54|69.90|85.42|88.96|95.21|
|posterior:linear-greedy|51.56|69.06|81.25|87.92|20.94|68.65|70.31|87.92|88.54|
|posterior:linear-exact|53.54|68.44|82.08|87.92|20.94|68.44|71.35|87.92|88.54|
|posterior:hidden-exact|51.15|63.96|77.19|86.15|19.17|63.96|70.52|86.15|86.67|
|posterior:hidden-list|51.15|61.87|80.62|86.15|19.17|61.87|76.56|86.15|86.67|
|posterior:hidden-guard|51.15|61.87|80.62|86.15|19.17|61.87|76.56|86.15|86.67|
|net:linear|47.81|56.98|56.98|61.56|20.94|56.98|56.98|58.85|69.17|
|posterior:hidden-bits|45.10|55.21|56.04|60.63|19.17|54.58|55.73|58.23|68.85|
|posterior:hidden-blind|45.10|55.21|56.04|60.63|19.17|54.58|55.73|58.23|68.85|
|net:hidden|45.10|55.21|56.04|60.63|19.17|54.58|55.73|58.23|68.85|
|net:deep|44.06|53.12|56.67|62.50|19.38|52.40|54.90|60.10|65.83|
|net:hard|43.96|53.12|53.12|57.71|20.94|53.12|53.12|55.00|66.56|
|net:joint|43.96|51.56|52.40|56.98|19.17|50.94|52.08|54.58|65.21|
|net:phrase|44.27|50.94|50.94|55.62|20.94|50.94|50.94|53.12|63.12|
|net:nn|37.40|44.58|44.58|49.06|20.94|44.58|44.58|46.56|57.40|
|net:grammar|30.73|43.12|49.06|53.85|8.54|40.94|48.85|51.67|61.98|
|route:defer|21.67|33.65|39.69|44.90|3.85|30.73|39.06|41.25|56.67|
|route:clock|21.67|29.48|34.38|39.69|3.85|26.77|33.65|35.94|53.12|
|route:hops|18.44|29.06|34.06|39.38|3.85|26.25|33.23|35.62|53.44|
|stem|16.15|26.77|31.77|37.08|3.85|23.96|31.04|33.33|50.73|
|net:schema|14.38|25.73|34.48|44.58|0.00|23.44|32.71|41.67|53.44|
|route:swap|7.60|25.31|31.77|37.19|3.85|21.98|31.15|33.33|50.42|
|bigram|10.42|23.96|31.35|36.56|2.08|19.06|30.21|33.02|47.08|
|content|7.19|21.77|31.35|37.40|2.08|14.79|29.27|35.62|46.77|
|bridge:capital|6.15|20.83|31.04|37.40|2.08|13.75|28.75|35.62|46.77|
|pack:typedday|3.44|16.35|26.56|40.52|0.00|6.87|20.21|33.85|46.56|
|bridge:outside|2.92|14.17|30.94|37.81|2.08|8.12|23.96|34.90|47.40|
|knap|2.81|14.06|25.00|37.50|0.00|8.02|19.48|33.96|46.56|
|mmr_0.5|6.25|12.50|23.23|42.29|0.00|9.48|19.79|35.62|47.71|
|neighbor_2|2.60|10.83|22.92|36.46|0.00|7.71|19.79|31.98|50.73|
|bm25|2.60|10.31|23.13|37.40|0.00|6.87|20.21|33.85|46.56|
|pack:column|2.60|10.31|23.13|37.40|0.00|6.87|20.21|33.85|46.56|
|base:raw|2.19|10.00|22.29|36.46|0.00|6.56|19.06|32.40|45.00|
|pack:split|3.23|9.48|21.04|37.40|0.63|7.71|17.71|34.27|45.52|
|prf_5_0.2|1.04|8.96|22.50|38.33|0.00|5.21|20.00|35.94|46.67|
|base:latest|3.33|8.75|12.29|23.23|0.00|5.42|10.62|20.83|27.40|
|cover|1.88|8.65|22.71|37.60|0.00|4.69|18.96|34.79|46.15|
|pack:typed|2.60|7.60|21.77|37.19|0.00|6.87|20.21|33.85|46.56|
|pack:event|1.46|7.40|20.00|36.67|1.25|17.08|31.56|42.08|51.35|
|tfidf|2.29|6.25|15.83|29.27|0.00|5.73|14.38|23.54|47.19|
|lookup|3.75|5.94|12.71|35.52|1.56|5.31|10.00|27.29|48.02|
|ppr|0.63|5.83|16.35|34.17|0.21|3.65|13.12|30.94|46.15|
|pair|2.40|5.73|11.04|24.58|1.35|4.79|8.75|22.19|34.38|
|random|0.21|0.31|1.25|2.81|0.10|0.31|0.94|2.29|5.52|

## Cost

Mean serialized text tokens, compressed bytes including header, uncompressed UTF-8 bytes, milliseconds to maintain all 12 sessions and to reload and index one state, milliseconds per warm query, and mean tokens delivered at 80. Indexes are reconstructed. Timing excludes grading, generator, file I/O and training. All synthetic systems used zero external model calls. Neural global parameters and vocabularies are additional shared costs in [models.csv](neural/models.csv). Index memory is ephemeral. CPU time can vary with caches and scheduler.

|System|Tokens|Bytes|UTF-8|Write|Reload|Index|Query|Used|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|posterior:linear-list|3077.8|1227.2|6133.3|2.277|0.286|8.926|0.400|68.040|
|posterior:linear-mass|3077.8|1227.2|6133.3|2.421|0.323|9.678|0.453|68.098|
|net:marginal|3077.8|1227.2|6133.3|2.295|0.319|9.515|0.651|66.657|
|posterior:linear-greedy|3077.8|1227.2|6133.3|2.271|0.281|8.673|0.474|73.350|
|posterior:linear-exact|3077.8|1227.2|6133.3|2.281|0.285|9.035|0.677|75.651|
|posterior:hidden-exact|3077.8|1227.2|6133.3|2.407|0.283|8.981|0.696|74.237|
|posterior:hidden-list|3077.8|1227.2|6133.3|2.390|0.306|9.814|0.456|67.953|
|posterior:hidden-guard|3077.8|1227.2|6133.3|2.301|0.303|9.308|0.441|67.953|
|net:linear|3077.8|1227.2|6133.3|2.189|0.274|8.981|0.179|68.518|
|posterior:hidden-bits|3077.8|1227.2|6133.3|2.362|0.316|10.038|0.228|68.514|
|posterior:hidden-blind|3077.8|1227.2|6133.3|2.312|0.318|10.167|0.224|68.514|
|net:hidden|3077.8|1227.2|6133.3|2.485|0.298|10.319|0.241|68.514|
|net:deep|3077.8|1227.2|6133.3|2.311|0.334|9.118|0.206|68.826|
|net:hard|3077.8|1227.2|6133.3|2.254|0.276|8.854|0.183|68.480|
|net:joint|3077.8|1227.2|6133.3|2.222|0.330|8.644|0.170|68.039|
|net:phrase|3077.8|1227.2|6133.3|2.427|0.296|9.127|0.202|68.711|
|net:nn|3077.8|1227.2|6133.3|2.421|0.293|8.996|0.194|68.546|
|net:grammar|3077.8|1227.2|6133.3|2.398|0.309|8.917|0.140|67.183|
|route:defer|3077.8|1227.2|6133.3|2.337|0.279|11.965|0.630|70.229|
|route:clock|3077.8|1227.2|6133.3|2.353|0.281|12.014|0.642|70.172|
|route:hops|3077.8|1227.2|6133.3|2.253|0.270|11.213|0.597|70.153|
|stem|3077.8|1227.2|6133.3|2.350|0.301|9.026|1.913|70.066|
|net:schema|3077.8|1227.2|6133.3|2.242|0.282|8.696|0.103|66.577|
|route:swap|3077.8|1227.2|6133.3|2.240|0.286|11.253|0.590|71.219|
|bigram|3077.8|1227.2|6133.3|2.278|0.297|8.997|2.108|70.549|
|content|3077.8|1227.2|6133.3|2.348|0.317|9.034|0.184|70.460|
|bridge:capital|3077.8|1227.2|6133.3|2.265|0.312|10.912|0.134|70.410|
|pack:typedday|3077.8|1227.2|6133.3|2.830|0.186|14.937|0.064|69.689|
|bridge:outside|3077.8|1227.2|6133.3|2.384|0.305|11.819|0.439|70.060|
|knap|3077.8|1227.2|6133.3|2.238|0.290|9.314|0.817|78.280|
|mmr_0.5|3077.8|1227.2|6133.3|2.364|0.291|8.730|0.248|67.216|
|neighbor_2|3077.8|1227.2|6133.3|2.205|0.309|8.629|0.162|68.124|
|bm25|3077.8|1227.2|6133.3|2.386|0.316|9.090|0.048|66.717|
|pack:column|2966.5|1023.1|6133.3|2.320|0.138|9.206|0.059|66.717|
|base:raw|3212.5|1342.5|7317.3|2.982|0.427|9.061|0.045|66.736|
|pack:split|3077.8|1227.2|6133.3|2.799|0.175|9.420|0.153|67.636|
|prf_5_0.2|3077.8|1227.2|6133.3|2.409|0.302|9.570|0.125|66.639|
|base:latest|2091.6|981.1|4149.4|2.188|0.204|6.139|0.040|66.794|
|cover|3077.8|1227.2|6133.3|2.275|0.314|9.076|0.328|70.706|
|pack:typed|3077.8|1227.2|6133.3|2.791|0.186|14.341|0.057|66.471|
|pack:event|3077.8|1227.2|6133.3|2.943|0.183|13.233|0.125|58.826|
|tfidf|3077.8|1227.2|6133.3|2.313|0.299|9.292|0.056|65.451|
|lookup|3077.8|1227.2|6133.3|2.214|0.291|8.875|0.253|69.112|
|ppr|3077.8|1227.2|6133.3|2.258|0.293|8.956|0.425|66.237|
|pair|3077.8|1227.2|6133.3|2.191|0.278|8.735|0.080|66.999|
|random|3077.8|1227.2|6133.3|2.355|0.289|9.236|0.102|68.846|

## Paired comparisons

Differences in points, two-sided 95% percentile intervals over 20,000 paired history resamples with seed 7611. Histories share a generator, model fit and vocabulary. Unadjusted intervals measure conditional variability. The last column applies the per-contrast gate at 80 only. A system claim also requires all prescribed comparisons and like-for-like information. [All metrics and family effects](tables/paired.csv) · [gained and lost items](tables/interventions.csv)

|Policy / control|Δ|Low|High|z|Festival|Campus|Gate|
|---|---:|---:|---:|---:|---:|---:|---:|
|posterior:hidden-bits / net:hidden|0.00|0.00|0.00|constant|0.00|0.00|False|
|posterior:hidden-bits / net:deep|2.08|0.63|3.44|2.85|2.29|1.87|True|
|posterior:hidden-bits / net:grammar|12.08|10.63|13.44|16.51|11.67|12.50|True|
|posterior:hidden-bits / net:nn|10.62|8.75|12.40|11.13|11.88|9.38|True|
|posterior:hidden-bits / posterior:hidden-blind|0.00|0.00|0.00|constant|0.00|0.00|False|
|posterior:hidden-guard / posterior:hidden-bits|6.67|5.83|7.60|14.25|6.04|7.29|True|
|net:linear / net:joint|5.42|3.65|7.19|5.87|4.79|6.04|True|
|net:linear / net:nn|12.40|10.52|14.27|12.49|13.33|11.46|True|
|net:hidden / net:linear|-1.77|-2.60|-0.94|-3.82|-1.46|-2.08|False|
|net:hidden / net:nn|10.62|8.75|12.40|11.13|11.88|9.38|True|
|net:hard / net:linear|-3.85|-4.79|-2.81|-7.40|-3.54|-4.17|False|
|net:nn / net:grammar|1.46|-0.42|3.23|1.52|-0.21|3.12|False|
|net:deep / net:hidden|-2.08|-3.44|-0.63|-2.85|-2.29|-1.87|False|
|net:deep / net:nn|8.54|6.15|10.83|6.94|9.58|7.50|True|
|posterior:linear-list / net:linear|16.98|15.73|18.23|26.61|16.25|17.71|True|
|posterior:linear-list / posterior:linear-mass|0.10|0.00|0.31|1.00|0.00|0.21|False|
|posterior:linear-list / posterior:linear-exact|5.52|4.27|6.77|8.21|4.38|6.67|True|
|posterior:linear-list / posterior:linear-greedy|4.90|3.54|6.25|6.86|5.42|4.38|True|
|posterior:linear-list / net:marginal|3.54|2.60|4.69|6.55|2.50|4.58|True|
|posterior:linear-exact / posterior:linear-greedy|-0.62|-2.08|1.04|-0.77|1.04|-2.29|False|
|posterior:linear-exact / net:linear|11.46|9.90|13.02|14.41|11.87|11.04|True|
|posterior:hidden-list / posterior:hidden-exact|-2.08|-2.71|-1.46|-6.41|-2.29|-1.88|False|
|posterior:hidden-list / net:hidden|6.67|5.83|7.60|14.25|6.04|7.29|True|
|net:marginal / net:linear|13.44|12.71|14.17|34.21|13.75|13.12|True|
|route:defer / route:hops|4.58|3.44|5.94|7.05|5.42|3.75|True|
|route:defer / route:clock|4.17|3.12|5.42|7.00|5.21|3.12|True|
|route:defer / route:swap|8.33|6.56|10.21|8.91|9.38|7.29|True|
|route:defer / bridge:outside|19.48|17.40|21.56|17.78|19.17|19.79|True|
|route:defer / stem|6.87|5.31|8.54|8.31|7.71|6.04|True|
|route:defer / content|11.87|9.69|14.06|10.34|11.25|12.50|True|
|route:defer / bm25|23.33|21.04|25.73|18.99|22.29|24.38|True|
|route:defer / knap|19.58|17.29|21.98|16.18|19.79|19.37|True|
|route:defer / ppr|27.81|25.73|30.00|25.55|26.67|28.96|True|
|route:defer / pair|27.92|25.94|30.10|25.81|28.75|27.08|True|
|pack:typedday / pack:typed|8.75|7.19|10.21|11.19|9.58|7.92|True|
|pack:typedday / bm25|6.04|5.21|6.87|14.27|6.25|5.83|True|
|pack:split / pack:event|2.08|1.35|2.81|5.82|2.29|1.88|True|
|pack:split / bm25|-0.83|-2.50|0.83|-0.97|-1.67|-0.00|False|
|pack:column / bm25|0.00|0.00|0.00|constant|0.00|0.00|False|
|bm25 / base:raw|0.31|-0.21|0.94|1.14|0.42|0.21|False|
|bm25 / random|10.00|8.44|11.46|12.79|11.46|8.54|True|
|bm25 / base:latest|1.56|-0.31|3.44|1.61|3.12|0.00|False|

## Stability of reference rankings

Spearman correlations with average ranks for ties among 12 classical methods, including negative controls. The two-history gate also selected the classical settings. The 12-history replication repeats each question in two wordings. The 24-history final changes graph families **and** wording. These are shifts in data and sample size, with fixed session count. The comparison is descriptive. A dash indicates no variance. Query latency is noisy. [Source](tables/agreement.csv).

|Measure|Gate to replication|Gate to final|Replication to final|
|---|---:|---:|---:|
|pres|—|—|—|
|full|—|—|—|
|b48|0.972|0.350|0.246|
|b80|0.974|0.855|0.879|
|b128|0.981|0.865|0.914|
|b256|0.902|0.584|0.775|
|one|0.949|0.501|0.553|
|multi|0.548|0.631|0.748|
|time|0.869|0.700|0.566|
|open|0.872|0.749|0.937|
|frac|0.988|0.816|0.776|
|k1|0.848|-0.237|-0.063|
|k3|0.903|0.765|0.497|
|k5|0.952|0.907|0.804|
|k10|0.958|0.691|0.764|
|k20|0.896|0.424|0.204|
|oracle|—|—|—|
|tokens|—|—|—|
|bytes|—|—|—|
|search|0.958|0.958|1.000|

## Logged compute

One thread per process on a local Intel Core i7-7500U. [Individual time files](tables/jobs.csv) include debug, calibration, compound batches and validation. These are summed timed commands, excluding code writing, downloads, standalone summaries and later clean-copy checks. The denominator differs from the design ledger. RSS measures process high water. No new GPU inference or answer generation.

|Directory|Jobs|≤5 s|Wall s|CPU s|Max KiB|
|---|---:|---:|---:|---:|---:|
|logs|61|54|277.27|276.59|164008|
|neural/logs|60|60|72.17|71.77|164728|
|packing/logs|30|30|46.79|46.61|164356|
|transfer/logs|17|15|70.54|69.82|273944|

Individual jobs and the costs of prior model inference must be distinguished. [Transfer audit](transfer/RESULTS.md) covers actual text, [neural study](neural/README.md) covers model fitting, [codecs](packing/RESULTS.md) covers storage alternatives and [the mechanism](MECHANISM.md) covers order interventions. [121 development comparisons](LEDGER.csv) preserve negative findings.
