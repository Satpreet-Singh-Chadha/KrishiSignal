# KrishiSignal — Judge pitch

## One line
Multilingual agricultural incident coordination powered solely by BharatGen Param 2: connect related reports, review original evidence and assign investigations.

## 30 seconds
India's agricultural extension teams receive recurring concerns in different languages. KrishiSignal connects related reports with Param 2, adds crop, region and time context, and gives officers an evidence-linked investigation queue. On our controlled five-language evaluation, cross-language top-1 rose from 12.5% to 95.83%. We also tested 1,000 historical records and 100 held-out queries. This is a working local prototype with a public recorded-results demo, designed for a supervised FPO pilot, not a crop diagnosis tool.

## 90 seconds
A farmer describes cotton bollworm in Marathi. Another reports the same concern in Hindi. A third describes it in English. If officers review each call separately, the shared concern can remain hidden.

KrishiSignal is a multilingual incident coordination platform for agricultural extension teams. We use BharatGen Param 2 Embedding as our only AI model to connect related reports; deterministic crop, state and time constraints help prevent inappropriate grouping. Officers inspect original evidence and assign investigations rather than accepting an AI-generated diagnosis.

We measured the language gap. On 48 authored reports and 24 positive test queries, cross-language Recall@5 rose from 5.21% with BM25 to 88.54% with Param 2. Grouping F1 reached 81.19%. On a separate historical benchmark with 1,000 reference reports and 100 held-out queries from 20 states, top-ranked crop/query-type agreement improved from 24% to 28%. This modest result is honest weak-label evidence, not verified incident accuracy.

We also tested abstention: a development-selected cutoff rejected all 12 held-out unrelated examples while retaining all 12 positives. The cutoff is experimental. Local vector retrieval measured 1.514 milliseconds at p95 on 1,000 precomputed vectors; the external API is slower.

Our next step is an independently validated FPO pilot and secure self-hosting of the same official model. KrishiSignal makes shared concerns reviewable and actionable, in the languages India's farmers use.

## Judge questions

| Question | Answer |
|---|---|
| Why Param 2? | Cross-script retrieval was substantially stronger than BM25 on controlled examples; one model only, no generation. |
| Isn't this existing analytics? | KCC-CHAKSHU already provides historical insights and alerts. Our contribution is a lightweight multilingual report-to-investigation workflow for smaller organisations; not first-ever agricultural analytics. |
| Is 95.83% real-world accuracy? | No. 23/24 authored cross-language positives. Historical label agreement is 28%, weakly labelled. Independent agronomic validation is next. |
| Why only modest historical gain? | Broad crop/query-type labels and numeric codes are imperfect proxies; the benchmark is harder and measures a different outcome. We report it in full. |
| How reliable is abstention? | 0/12 unrelated accepted at 0.80 in a small held-out stress test, all 12 positives retained. Production cutoff remains 0.55, requiring further validation. |
| Does it scale nationally? | Measured exact retrieval at 1k records, not national deployment. 8.192 GB raw per million native vectors; use partitioned ANN, cache, background workers and secure metadata store for future scale. |
| What after event access? | Recorded demo and baseline remain usable. Live inference requires authorised API or self-hosted official Param 2; not another model. |
| Who buys? | FPOs, NGOs, universities, agricultural extension operators; prospective pilot, no signed customers or validated pricing. |
| What about wrong groupings? | Source evidence, crop/state/time restrictions and human review. Related concerns are not confirmed disease outbreaks. |

Public replay: https://satpreet-singh-chadha.github.io/KrishiSignal/
Repository: https://github.com/Satpreet-Singh-Chadha/KrishiSignal
Full three-minute walkthrough: [DEMO.md](DEMO.md).
