# Final evidence audit

Original participant-generated evaluation imported without altering its bytes. Run UTC: 2026-12-17T04:28:15.259583+00:00. SHA-256: `1902836eb94e80077d8271ef94c7787bf32b0313e945ac8ba435a49e77d0d9a7`.

- All 24 positive-query rankings for each engine matched known corpus IDs, language and topic labels.
- All six reported retrieval aggregate metrics recomputed from the returned rankings. Pair precision, recall and F1 recomputed from recorded pair counts; cluster membership itself was not saved by the original evaluator.
- Negative query outcomes were recorded as totals (1/3 Param, 0/3 lexical). The initial evaluator did not record individual negative rankings; newer runs do.
- Unit and HTTP integration tests passed on the final repository tree. Logs in this folder.
- No new live API calls were made by finalization. The original run's measured scores are preserved, not independently rerun.
- Actual outputs are in `returned_reports.csv`; original result file in `evaluation.json`.
- Controlled authored examples, no independent agronomist annotation or production deployment.
