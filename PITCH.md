# Judge-facing pitch

## One line
KrishiSignal turns multilingual agricultural concerns into evidence-linked issue groups and accountable investigations.

## 30 seconds
Farmers can describe the same problem in different languages. KrishiSignal uses BharatGen Param 2 Embedding to connect related reports with crop, state and time context, show original evidence and let extension officers assign investigations. On our controlled 48-report benchmark, cross-language Recall@5 increased from 5.21% with keyword retrieval to 88.54% with Param 2. We are building a practical coordination layer, not a chatbot or crop diagnostic system.

## 90 seconds
India's agricultural extension network already receives millions of farmer queries. These individual reports can hide shared concerns, especially across regional languages and different wording. An officer needs to know what concerns deserve investigation, where they are being reported and which source records support the decision.

KrishiSignal is a multilingual agricultural intelligence and response console. Using only BharatGen Param 2 Embedding, we connect semantically related reports, constrain local groups by crop, state and time, and present the original evidence. Officers can investigate, assign responsibility and track progress without generated agricultural advice.

We tested 48 authored reports, 24 paraphrases and three unrelated queries in English, Hindi, Marathi, Odia and Kannada. Cross-language top-one accuracy rose from 12.5% to 95.83%; pairwise grouping F1 rose from 1.65% to 81.19%. These are controlled results, not independent field accuracy. One unrelated query returned a hit, and we still miss some valid links. Those failures matter for our pilot plan.

The prototype uses cached report vectors and a local database. One million 512-dimensional float32 vectors would require about two gigabytes of raw storage, with indexing overhead additional. The same official model has a documented self-hosting path. Our next step is an FPO or extension pilot with authorised data and independent labels.

KrishiSignal: every farmer's concern, one collective signal.

## Judge Q&A
**Why Param?** Cross-language meaning matching measured against BM25. Param is the sole AI; no translation or generative model. **Why not another dashboard?** The contribution is evidence-linked, crop/state/time-bounded grouping plus persistent human response assignment. Existing agricultural query analytics are prior work; no claim of first-ever clustering.

**Is this a disease detection system?** No. It flags shared reported concerns for investigation; symptoms may have different causes. Counts are reports, not unique people or disease prevalence.

**What is the evaluation weakness?** Small same-author corpus; original run missed ~31.67% of relevant pairs and accepted one of three unrelated queries. Independent bilingual labels, hard negatives and calibrated thresholds needed.

**How does it scale?** Tested local exact search capped at 5k rows/scope; not production. Cache unique texts, queue inference, partition by region/crop/time, add ANN and exact cosine checks. Native 2,048-dimensional raw storage is 8.192 GB per million vectors; 512-dimensional projection 2.048 GB. Reduced-dimension quality must be tested.

**Who adopts it?** FPO/extension teams and helpline operators; begin with a small authorised pilot and measure triage/closure, willingness to pay. No signed customer or government partner claimed.

**After the API ends?** Saved actual evaluation outputs and the explicit baseline are available offline; new inference requires official Param self-host or authorised API. No fake live mode and no shared event key.
