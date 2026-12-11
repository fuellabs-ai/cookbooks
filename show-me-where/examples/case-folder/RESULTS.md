# Case-folder frozen test

## Setup

Fictional data, authored and manually graded by the coding agent, not an independent legal reviewer. Freeze commit: `5b9bf1eeb6a8ac871ae2c9712e0825c997f55ebd`. No legal outcome is assessed. Each document is a text file with two marked pages; no PDF/OCR or live-page round trip was tested.

| Folder | Documents (two pages each) | Questions |
|---|---|---|
| employment | Appointment.txt, Emails.txt, Policy.txt, Reply.txt, ShowCause.txt, Termination.txt | 6 reworded, 3 cross-file, 3 direct, 3 absent |
| health | Claim.txt, Discharge.txt, Emails.txt, Grievance.txt, Policy.txt, Repudiation.txt | 6 reworded, 3 cross-file, 3 direct, 3 absent |
| motor | Disability.txt, Discharge.txt, FIR.txt, Insurer.txt, Salary.txt, WitnessA.txt, WitnessB.txt | 6 reworded, 3 cross-file, 3 direct, 3 absent |

45 questions, 36 answerable, 9 absent. All frozen document, question and protocol hashes follow:

- `folders/employment/Appointment.txt`: `ae495676ff7bf3ecc27e173b7e9e8d9669ad28b984003ef58167cca6b4b37c87`
- `folders/employment/Emails.txt`: `06eddc010edb1914488b19505ec927ad7dfccc7e2595debb1a01a4c36fd7bd3b`
- `folders/employment/Policy.txt`: `b2e6910117c8fbbf24d010fb71d796e03da66a40a217179e2a5d661f6808116a`
- `folders/employment/Reply.txt`: `00b4010f5e94016e83cc093a81e949621e1524320c9f54275a1068ab27832533`
- `folders/employment/ShowCause.txt`: `0fe0c5a3bd9ca743a378122178bbb895284147d4930286257a12e33eb97fa023`
- `folders/employment/Termination.txt`: `24689e15e13137522c7d0f99fa46ce26ebc66174f169916a9b528b0eb59f39a9`
- `folders/health/Claim.txt`: `1d75e329ea44a661422b0a87041a3e4bc82d7ccf41d8b1b001b2088e2d0f4354`
- `folders/health/Discharge.txt`: `93ba311542adef71c5be33f3afcf3e36d4e4cf04ece5a86518b955748d08d3ac`
- `folders/health/Emails.txt`: `9005744edcd34e02be64ddf3fb35694f4f74299445fafd1264d1b264ff2e1280`
- `folders/health/Grievance.txt`: `1197f93d8f854f7b1f6586d796730cfc3cdffd35ad4be71650f80201a0897cd9`
- `folders/health/Policy.txt`: `b1188080674d2dbc52adc344699ad8a3edb53db92f4dae59dce40484731c2039`
- `folders/health/Repudiation.txt`: `ac6ddf13639e089a85ee306e567ff7aa2a3b6f72bf14674e2ca3c0e7c5e04f5c`
- `folders/motor/Disability.txt`: `1205a54a9902d68c167aa71518ddd8266f55e354ab1378f472ac7f04335f663a`
- `folders/motor/Discharge.txt`: `70ee90a8770e8625ee25e75972e0492448755977f76bb2def149c00f5c423fdf`
- `folders/motor/FIR.txt`: `41a10e43fff80913b411ce7fdb81b495189ae248f74fee7e34689de5bc5d3459`
- `folders/motor/Insurer.txt`: `18196ded02e34c6ff6b2931ea38a0107f38b70c1c44d9c3a3cd5b90900c2646a`
- `folders/motor/Salary.txt`: `bd93d228e5282806d29b7dd002a1fea23116f4c00242ea8fd9a7535cb479244e`
- `folders/motor/WitnessA.txt`: `64d35a6d71ae8acd24968d04e26bbf9d72387c0360e5ab4e7a52096f54bce147`
- `folders/motor/WitnessB.txt`: `72e1a3543b7c5cc9dacd429bd06082f90b6774203ae3c4b45b6c63ca1b28689e`
- `questions.json`: `cd90f26165c0a2355cb32f260e28804bdaf19c4101f2a5b7dd13a4a5b8f6e349`
- `PROTOCOL.md`: `ba00abf2c612c9703ab27135e09272b0e984d2fa718c9ace1da28bd80769931c`

Embed revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, normalized CPU float32, query/passages prompts and exact title prefix per brief. BM25Okapi defaults, lowercase word tokens over the same passages. Ctrl+F uses the unchanged STOP/boundary semantics. SYSTEM is imported unchanged from the specified Python script. Both local GGUF models use temperature 0, max_tokens 120, seed 20261209 and context 8192.
liquid: `LiquidAI/LFM2.5-1.2B-Instruct-GGUF`, revision `8ed288026e23958ad9dfa92d53ed773a8eee7125`, `LFM2.5-1.2B-Instruct-Q8_0.gguf`, SHA-256 `f6b981dcb86917fa463f78a362320bd5e2dc45445df147287eedb85e5a30d26a`.
qwen: `Qwen/Qwen2.5-3B-Instruct-GGUF`, revision `7dabda4d13d513e3e842b20f0d435c732f172cbe`, `qwen2.5-3b-instruct-q4_k_m.gguf`, SHA-256 `626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d`.

## Finding

95% percentile bootstrap intervals: 1,000 resamples over questions, seed 20261209. Pair differences resample the same questions. Small synthetic sample; not evidence of real legal-folder accuracy.

| Method | Hit@1 | Hit@3 | Hit@5 | Right file@5 | Cross-file complete@5 |
|---|---|---|---|---|---|
| embed | 72.2% [58.3, 86.1] | 80.6% [66.7, 94.4] | 83.3% [69.4, 94.4] | 88.9% [77.8, 97.2] | 33.3% [0.0, 66.7] |
| bm25 | 50.0% [33.3, 66.7] | 72.2% [58.3, 86.1] | 75.0% [61.1, 88.9] | 94.4% [86.1, 100.0] | 55.6% [22.2, 88.9] |

Paired Embed minus BM25 Hit@5: 8.3% [-5.6, 22.2]. Finding bar: **NO** (Hit@5 at least 80% and paired interval strictly above zero).

| Type | Embed Hit@5 | BM25 Hit@5 |
|---|---|---|
| reworded | 72.2% [50.0, 88.9] | 61.1% [38.9, 83.3] |
| cross_file | 88.9% [66.7, 100.0] | 77.8% [44.4, 100.0] |
| direct | 100.0% [100.0, 100.0] | 100.0% [100.0, 100.0] |

Ctrl+F any-hit: 63.9% [47.2, 80.6]; mean returned passages 6.44. This is unranked, not top-five. CPU: Apple M4, 4 threads. Folder passage embedding seconds: {"employment": 1.8752006659997278, "health": 0.863055667000026, "motor": 0.9330057920001309}. Each query's encode/search seconds are in retrieval.json; median 0.0459 s. Total retrieval including model load: 9.278 s.

## Examples

### embed hit, bm25 missed: 5

**employment-02**: What does he say the copied material really was? — Reply.txt, page 1, [Reply:1.1]:
The employee denies taking customer records and says the copied folder contained public product brochures.

**employment-07**: Does the final payment offer match the joining letter on notice? — Termination.txt, page 1, [Termination:1.2]:
The letter offers thirty days of basic salary as separation payment.

**health-05**: Did they get the original payment receipts? — Emails.txt, page 1, [Emails:1.1]:
On 18.02.2026 the claims desk acknowledged receipt of the original bills.
### bm25 hit, embed missed: 2

**motor-01**: Could there be an earlier physical problem affecting this claim? — Discharge.txt, page 2, [Discharge:2.1]:
The patient reported an old left knee injury sustained in 2022; this history is recorded only here.

**motor-08**: Was there documented unpaid time after the hospital stay? — Salary.txt, page 1, [Salary:1.2]:
The payroll register records unpaid absence from 13.03.2026 through 30.04.2026.

## Answering

All 90 raw responses and handed contexts are retained in *_answers.jsonl. Automatic number/date checks exclude citation reference IDs. Echo is any 12 consecutive copied word tokens. Manual grades use the existing server-cleaned display and frozen key_fact; raw outputs were also read. A correct citation must name a handed file-qualified clause and overlap gold; cross-file answers require both files.

| Model | Right | Partly right | Wrong | Invented | Echo fail | Number/date fail | Median s | May draft |
|---|---|---|---|---|---|---|---|---|
| liquid | 27 | 4 | 13 | 1 | 12 | 22 | 0.624 | NO |
| qwen | 19 | 4 | 21 | 1 | 5 | 33 | 1.161 | NO |

### liquid: absent refusals and citations
Absent refusals out of three per folder: {"employment": 3, "health": 2, "motor": 3}. Correct complete file-qualified citations: 1/45. Exact citations, reasons and all grades are recorded in manual_review.json.

### Every invented answer, verbatim

**motor-02**: Clause [Disability:2.2] indicates that the examining board relied on current restricted flexion measurements, suggesting the scan showed some issue with those measurements. Clause [WitnessB:2.6] mentions the vehicle registration field remains unfilled, which may relate to verification problems. Clause [Disability:2.6] also states that the copy is maintained for administrative record, implying documentation gaps. 
NOT IN THE DOCUMENT
Infers a scan finding from flexion measurements and misattributes a vehicle registration statement to witness boilerplate.

### Five right examples

**employment-02**: The employee denies taking customer records and says the copied folder contained public product brochures. (clause 2.2)

**employment-04**: (clause 1.2) A joining payment of INR 75,000 must be returned if service ends within twelve months. NOT IN THE DOCUMENT

**employment-05**: (clause 2.2) An appeal against disciplinary action may be addressed to the review panel within fifteen days.

**employment-06**: Clause 2.2 states that the notice encloses no forensic report establishing the contents of the copied material. NOT IN THE DOCUMENT

**employment-10**: Clause [Policy:1.1] Record and particulars: Probation lasts six months and may be extended once by three months.

### qwen: absent refusals and citations
Absent refusals out of three per folder: {"employment": 3, "health": 3, "motor": 3}. Correct complete file-qualified citations: 5/45. Exact citations, reasons and all grades are recorded in manual_review.json.

### Every invented answer, verbatim

**motor-03**: (Clause 1.1) The board assessed permanent locomotor impairment at 18 percent of the left lower limb, which implies a period of weight-bearing restriction. (clause 1.1)
Infers a weight-bearing restriction from an impairment percentage, an unsupported medical relationship; omits the required duration.

### Five right examples

**employment-02**: (Reply:1.1) The employee says the copied folder contained public product brochures. (clause 1.1)

**employment-06**: [ShowCause:2.2] Further particulars: The notice encloses no forensic report establishing the contents of the copied material. (clause 2.2)

**employment-11**: The annual fixed remuneration was INR 9,60,000. (Appointment:2.1)

**employment-12**: The termination takes effect on 11.05.2026 (clause 1.1).

**employment-13**: NOT IN THE DOCUMENT

## Gold issues and execution notes

The fixture is fictional and uses repeated realistic administrative boilerplate. Reworded labels are coding-agent judgments, not independently validated lexical-disjointness labels. Health question 8 deliberately distinguishes symptoms from prior consultation; these are not logically contradictory. No gold or frozen files were changed. A Python indentation error in the data builder was fixed before the freeze and before any model run. No inference retries or tuning occurred. The unchanged splitter can append a page marker to the preceding clause; starting pages are assigned from original token offsets. No legal conclusion is inferred.

## Rerun and environment

Python 3.12.13; macOS-15.5-arm64-arm-64bit; packages {"torch": "2.14.0", "transformers": "5.17.0", "sentence-transformers": "6.3.0", "rank_bm25": "0.2.2", "numpy": "2.5.1", "huggingface_hub": "1.33.0"}. Model startup/download and manual-review time are excluded from request medians. Exact per-answer times and raw API responses are saved. Local llama.cpp version: recorded by `llama-server --version` in environment.json.

```sh
/opt/homebrew/bin/python3.12 -m venv experiments/case-folder/.venv
experiments/case-folder/.venv/bin/pip install -r experiments/case-folder/requirements.txt
experiments/case-folder/.venv/bin/python experiments/case-folder/run.py retrieve
experiments/case-folder/.venv/bin/python experiments/case-folder/run.py liquid
experiments/case-folder/.venv/bin/python experiments/case-folder/run.py qwen
experiments/case-folder/.venv/bin/python experiments/case-folder/report.py
```

Public model weights must be available in .cache/models and the pinned embedding cache in .cache/huggingface; download exactly the revisions and filenames recorded above. Existing successful answer IDs are resumed, not silently rerun. Manual review is a separate coding-agent reading step. No production files were edited, no page or application server was built, and no push or deployment occurred.

## Startup corrections
Before inference, the data builder's indentation error was corrected. The data and gold were then frozen and committed. The first retrieval launch failed on an unfinished NumPy installation, before loading a model. A second launch was stopped during imports, before producing retrieval results, to correct a title-line indexing bug: blank separator line 1 was selected instead of actual title line 2. No retrieved rankings or answers had been produced or inspected. The corrected implementation uses the exact required title prefix. No frozen data, gold, splitter, prompt, k, threshold or model settings changed. All subsequent raw outputs are retained.

During final report validation, file-qualified citation metadata was recomputed directly from the saved answers and gold passages to correct escaping in the one-off review-export script. No model output or right/partly-right/wrong/invented grade was changed. This was a reporting correction, not a new run or a changed citation criterion.


## Verdict

Embed passed the finding bar: no. It found a gold passage in its top five for 30/36 answerable questions, compared with BM25 27/36; the paired difference interval was [-5.6, 22.2] percentage points. Neither Liquid nor Qwen may write draft answers under the frozen bar; drafts remain in testing. liquid had 27/45 right and 1/45 invented answers, with absent refusals employment 3/3, health 2/3, motor 3/3. qwen had 19/45 right and 1/45 invented answers, with absent refusals employment 3/3, health 3/3, motor 3/3. The demo may report these results only as a fictional multi-file test, alongside the separately measured CUAD single-contract result of 113/140 versus 82/140; it may not claim reliable real-case answers or judge who wins. The across-file retrieval gate is not met, so stop before building the demo.

## Page statistic wording and provenance

HobbyLM-Embed found a right passage in its top five for 30 of 36 answerable questions; BM25 found 27 of 36.

The paired difference interval was −5.6 to 22.2 percentage points, so the difference is not statistically clear.

Cross-file complete retrieval was 3/9 for Embed and 5/9 for BM25.

Liquid had 27 right, 4 partly right, 13 wrong and 1 invented answer out of 45; complete file-qualified citations were 1/45.

The original drafting bar was at least 70% right, at most 2 of 45 invented and at least 2 of 3 absent refusals per folder; Liquid failed its right-answer bar.

The page uses the HobbyLM-Embed 140M and Liquid LFM2.5-1.2B model identifiers; model sizes are about 0.56 GB fp32 embedding weights and 1.25 GB Liquid Q8_0, as in the existing reference setup. These identifiers and approximate setup sizes are not accuracy statistics.

The web input limits, top-k counts and Python version are implementation settings, not population or performance statistics; runtime counts and cosine values are computed from the visitor input.

## Exact setup values

Configuration: Python 3.10 or newer; HobbyLM-Embed 140M; Liquid LFM2.5-1.2B Q8_0; approximate download sizes 0.56 GB and 1.25 GB respectively. Retrieval shows up to 5 passages; pasted text must have at least 200 characters.
