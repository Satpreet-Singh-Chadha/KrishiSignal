# BharatGen Embeddathon — final form answers

Team lead submits once using registered details by 9 PM IST on 17 December 2026. [Official event page and submission link](https://bharatgen.com/events/embeddathon/). Use actual personal/team details and supply the event key only if requested by the official form; never paste it into public fields or GitHub.

## Project name
KrishiSignal

## Use case / problem statement
Agricultural extension teams receive repeated concerns across Indian languages and inconsistent wording. KrishiSignal connects related reports while retaining crop, region, time and original evidence, helping officers identify shared concerns and coordinate investigations rather than reviewing every report individually. It does not diagnose disease or generate agricultural advice.

## What it does (2–3 lines)
KrishiSignal uses BharatGen Param 2 Embedding as its only AI model to match and group multilingual agricultural reports. Officers review source evidence, regional/time context and investigation priorities, assign persistent response tasks and export a review queue. An interactive recorded demo exposes real model results and a reproducible comparison with BM25.

## Who it helps
Agricultural extension officers, Farmer Producer Organisations, agricultural universities, NGOs, helpline supervisors and agri-tech operators in India.

## Quality of results / evaluation
On 48 authored reports, 24 positive queries and three unrelated queries across five languages, cross-language Recall@5 improved from 5.21% (BM25) to 88.54% (Param 2); cross-language top-1 was 95.83% and grouping F1 was 81.19%. Separately, 1,000 historical reference records and 100 held-out queries from 20 states produced 28% top-1 crop/query-type agreement versus 24% BM25. An authored threshold experiment rejected 12/12 unrelated held-out queries while retaining 12/12 positives at an experimental 0.80 cutoff; runtime cutoff is unchanged. Local semantic retrieval p95 was 1.514 ms on precomputed vectors, excluding API. Controlled cases are authored; historical labels are weak proxies, not independently validated incident truth.

## Feasibility / future plans
A tested local Python/SQLite/NumPy prototype with cached Param 2 embeddings, deterministic grouping and a persistent review workflow. At 2,048 float32 dimensions, one million vectors require 8.192 GB raw; a future pilot would use regional partitions, background ingestion and ANN indexing, with independent bilingual labels, privacy/security review and officer feedback. Use the same official self-hosted model after temporary API access ends. No production deployment or customer adoption is claimed.

## Languages tested
English, Hindi, Marathi, Odia and Kannada (controlled multilingual tests).

## Public GitHub repository
https://github.com/Satpreet-Singh-Chadha/KrishiSignal

## Optional demo link
https://satpreet-singh-chadha.github.io/KrishiSignal/

Describe as **interactive recorded-results demo (not live inference)**. If the field explicitly requires a live inference endpoint, leave it blank rather than mislabeling the public replay.

## Optional deck
https://github.com/Satpreet-Singh-Chadha/KrishiSignal/blob/main/extra/KrishiSignal_Pitch.pptx

## Team details
Use registered email, team name/members, actual ages/participation mode/background and Techfest IDs if requested. Verify eligibility, originality and declarations personally. Never invent information. Confirm the GitHub and demo links open signed out before submitting.
