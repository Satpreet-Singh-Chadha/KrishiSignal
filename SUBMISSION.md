# Official submission form — ready-to-copy fields

Submit once as team lead: https://bharatgen.com/events/embeddathon/submissions/ — closes 9 PM IST, 17 Dec 2026. The required GitHub repository must be public. The form asks for the event API key privately; never publish it in a repository, demo link or slide.

## Project name
KrishiSignal

## Use case
Indian agricultural extension teams receive repeated concerns in different languages and inconsistent wording. For example, farmers describing cotton bollworm in Hindi, Marathi and English may generate separate records even when the reported concern is shared. KrishiSignal groups related reports with crop, state and time constraints, surfaces original evidence and helps officers coordinate investigations instead of reviewing every record in isolation. It does not diagnose disease or generate advice.

## What it does (2–3 lines)
KrishiSignal uses BharatGen Param 2 Embedding as its sole AI model to match and group related multilingual agricultural reports. Officers inspect original evidence, district coverage and time-window signals, assign investigations and export a review queue. It includes a reproducible BM25/Jaccard comparison and a recorded evaluation viewer.

## Who it's for
Agricultural extension officers, Farmer Producer Organisations (FPOs), agricultural universities, helpline supervisors, NGOs and agri-tech operators in India.

## Future plans / vision
Pilot with an FPO or extension team using authorised historical data and independent bilingual agronomist labels. Add stable reviewed groups, secure tenant controls, incremental embedding workers and partitioned vector indexing. Use the same official Param 2 model via self-hosting after event access ends, subject to GPU availability and licence. Measure triage time, false merges, closure and cost; expand to additional languages only after testing.

## Languages tested
English, Hindi, Marathi, Odia, Kannada.

## Optional presentation
Use `extra/KrishiSignal_Pitch.pptx` in the public repository; no separate external link needed if the form accepts a repo-hosted PPT. Public live demo not deployed; leave optional field blank. Never expose a participant-only key through a public application.

## Evidence highlights (for description or jury)
Original participant-run controlled evaluation: 48 authored reports, 24 positive paraphrases and three unrelated queries. Cross-language-only Recall@5: 5.21% BM25 → 88.54% Param 2. Top-1 cross-language topic accuracy: 12.50% → 95.83%. Group pairwise F1: 1.65% → 81.19%. One unrelated query returned a hit. Not independent field validation. The repository includes original detailed outputs after finalization.

## Team details and confirmations — team lead completes
Use registered team lead email, phone, actual member names, solo/team name, participation mode, team background and age; optional Techfest IDs if assigned. Provide the correct registered event key only in the official form. Verify eligibility, originality and acceptance of jury decisions personally. Do not invent team details or certify on behalf of another person.
