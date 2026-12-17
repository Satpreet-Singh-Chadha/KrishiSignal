# Evaluation: multilingual retrieval and issue grouping

## Protocol
The original live run was performed by the participant on Windows, 17 December 2026 at 04:28:15 UTC, using the registered Param 2 endpoint. The terminal reported a successful 2,048-dimensional model smoke test and paired evaluation. The aggregate values below are transcribed from that output; import the participant's original detailed JSON before publication (`FINALIZE_WINDOWS.bat`). The finalizer recomputes ranking metrics against the provided corpus, not fresh inference.

- Corpus: 48 authored examples, eight topics, six reports per topic, three languages per topic; 24 paraphrases (three per topic) and three unrelated queries. English, Hindi, Marathi, Odia and Kannada. Inputs and expected labels: `evaluation/corpus.csv`, `evaluation/queries.csv`. Same author; no independent validation.
- BM25 (retrieval) and Jaccard (grouping) versus Param 2 normalized cosine. Same fixed corpus and queries, no labels used by the inference or grouping logic. Top-five MRR, top-1 and recall. Recall@5 maximum is 5/6 (83.33%). Cross-language-only rankings exclude same-language documents before truncation; four relevant docs per query. Positive relevance means the same authored topic, not diagnosis.
- Pairwise grouping uses same topic vs same predicted group, with state/crop/time constraints. Jaccard threshold 0.40, cosine 0.78; Param retrieval cutoff >0.55. Thresholds were not validated on independent cases. Negative results are hits passing the cutoff.
- Timing includes local retrieval and, on the first live query, API and initial indexing work. No production latency or direct compute comparison claimed.

| Metric | Lexical | Param 2 |
|---|---:|---:|
| Recall@5 | 0.2917 | 0.7292 |
| MRR@5 | 0.8819 | 1.0000 |
| Top-1 | 0.7917 | 1.0000 |
| Cross-language Recall@5 | 0.0521 | 0.8854 |
| Cross-language MRR@5 | 0.1250 | 0.9722 |
| Cross-language Top-1 | 0.1250 | 0.9583 |
| Pair precision | 1.0000 | 1.0000 |
| Pair recall | 0.0083 | 0.6833 |
| Pair F1 | 0.0165 | 0.8119 |
| Unrelated queries with hits | 0 / 3 | 1 / 3 |
| Groups | 47 | 14 |
| Query median (ms) | 0.268 | 1465.003 |
| Query p95 (ms) | 0.318 | 2147.61 |

## Interpretation and limitations
Param matched the top relevant report for 24/24 positive queries and the cross-language top result for 23/24. Cross-language Recall@5 improved 83.33 percentage points (~17×). Pairwise F1 improved from 1.65% to 81.19%; 68.33% pair recall shows remaining splits. One unrelated query passed the cutoff. The 48-to-14 group reduction is an illustrative workload consolidation, not measured time savings. The corpus is small, authored, not representative of real-world call traffic; historical KCC records are for functional demonstration, not ground truth. Future independent bilingual agricultural labels, threshold calibration on development data, held-out regional/time samples, code-mixed text and real-world hard negatives are needed. Do not generalize these scores to all 22 languages or deployed agricultural systems.

## Inspect and reproduce
`evaluation/reported_live_summary.json` preserves the terminal-reported aggregate data. `evaluation/baseline_build.json` preserves a separate earlier local baseline with per-query rankings. The finalizer imports the original paired `evaluation.json` from the participant's computer unchanged, checks all positive rank IDs, recomputes per-query and aggregate retrieval metrics and checks pair-count arithmetic. It creates `returned_reports.csv` with the original returned text and relevance labels for each positive query. The initial evaluator saved aggregate negative outcomes, not individual negative rankings or cluster membership; do not invent these. A new `--live` run now also records negative rankings, but is not required for the original evidence. `EVIDENCE_AUDIT.md` is created on successful import. The in-app recorded viewer never calls the model.

Reproduce if authorised API access remains: `python src/connect_param.py --evaluate`. To rerun just the deterministic baseline without replacing published evidence, back up `evaluation/evaluation.json` first (the evaluation script writes to that path). The source and exact query inputs are included.
