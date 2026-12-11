# Does the paper actually say that? — fixed protocol

Training contamination check (before inference): the public model card and training notes describe scientific pretraining, citation pairs, MTEB training splits and checkpoint selection on MTEB. They do not enumerate Qasper, SciFact or BEIR membership. Absence of a name is not proof of absence. Mark Parts A and B **possibly seen in training; membership unknown**. No held-out/zero-shot claim will be made. Model: harims95/hobbylm-embed-140m, revision ea708cee107818fa0c1871eebd26d82a1e3fb1aa; live FP32 ONNX CPU, 512-token query/passsage prefixes, normalized dot product.

## Pass bars fixed before inference

- Demo: Embed top-3 on 16 Part C reworded claims must beat BM25 by ≥10 percentage points, and Qasper top-3 must be no more than 5 points below BM25. Below-BM25 SciFact retrieval must be disclosed on the page.
- Number badge: ≥14/16 misquotes caught, ≤2/16 faithful claims false-flagged.
- Written line: invented ≤2/64, correct not-found ≥14/16, wrong + invented ≤7/64. Citation failures additionally suppress individual lines. Content labels are counted independently of bad citations.
- Verdict: measurement only, never on page; no pass bar. Report accuracy and false SUPPORT on wrong/unsupported claims.
- Missing measurements do not pass a bar. No tuning or model rerun to clear any failed bar.

## Fixed verdict prompt

System: `Read the provided passages. Classify the claim using only those passages. Reply with exactly one of SUPPORT, CONTRADICT, DON'T SAY. SUPPORT means every material part is explicitly backed by the passages, including scope and caveats. CONTRADICT means the passages explicitly disagree. DON'T SAY means there is insufficient information.`

User: `Passages:\n{passages}\n\nClaim: {claim}`

Temperature 0, Liquid LFM2.5-1.2B Q8_0 via llama.cpp, 120 output tokens. For Part C, top five Embed passages. For 100 SciFact dev claims, gold abstract; first 100 evidence-bearing claims in source order, fixed before running. Hybrid B1: reciprocal-rank fusion of Embed and BM25 ranks, k=60, no tuning. Wilson 95% intervals on hits; paired data and corpus correlation limit interpretation.

## Preparation and permissions

Paper text and Qasper/SciFact corpora are local test files only, excluded from git. No paper text ships with the page or cookbook. arXiv's server-content restriction prevents serving default-licensed papers through /api/arxiv; that route checks licences and refuses them. The personal-research reader shares extraction code and may fetch default-licensed papers locally. This is a recorded deviation from fetching all Part C passages through the public API. Access uses a single connection, generic User-Agent, ≥15 seconds between requests, memory-only server cache and no PDF delivery. No model run has occurred at protocol creation.

Licence checks: Qasper's official dataset card declares CC BY 4.0 (test v0.3). SciFact's official repository LICENSE.md declares CC BY 4.0 for claims/evidence and ODC-By 1.0 for S2ORC abstracts, rather than the brief's expected CC BY-NC. Both datasets are used only for local evaluation regardless. Sources: https://huggingface.co/datasets/allenai/qasper and https://github.com/allenai/scifact/blob/master/LICENSE.md .

Known key limitation recorded during the run, before verdict inference: Part C assigns every overstatement DON'T SAY. Some overstatements (for example, BERT requiring no output layer, InstructGPT eliminating all mistakes, and QLoRA's benchmark being trustworthy) are explicitly contradicted by their gold passage and could reasonably be labelled CONTRADICT instead. The frozen key remains unchanged. Treat exact three-way Part C verdict accuracy as affected by this annotation weakness; the main false-SUPPORT metric still has the same non-SUPPORT denominator. This does not affect the retrieval, number or written-line bars.

Paragraph UI abstention setting: 0.680 cosine, borrowed unchanged from the existing show-me-where recipe's lower cutoff, chosen without examining any A2 scores. This is not calibrated for papers. Below it the UI says 'no close passage in these papers' and labels the displayed matches as closest context. Paragraph top-1 hit reporting measures ranking before this UI cutoff. A cutoff is not evidence that an absent claim is absent from the full paper.

Backend transition before any scores or gates were inspected: {"qasper_cpu_completed_papers": 15, "qasper_cpu_completed_questions": 51, "remaining_qasper": "Sentence Transformers pinned revision, fp32 MPS, 512 tokens, normalize and round 6 decimals; text limited 4000 chars, same as API", "scifact": "Initial CPU attempt interrupted during corpus embedding before any ranked result was written; completed on same pinned FP32 model via MPS", "part_c": "Original fp32 ONNX CPU run retained", "reason": "runtime performance only; no bar or aggregate score inspected before backend switch"}. No completed question was rerun to improve a metric. The unfinished in-flight Qasper document and incomplete SciFact corpus embedding were restarted; no completed ranked results were lost. This is a mixed-backend quality evaluation, not a CPU timing benchmark.

A performance-only expert batching implementation was checked on eight unrelated fictional sentences: cosine to the live CPU ONNX backend ≥0.9999999899, maximum element difference versus reference FP32 MPS 1.06e-7. It computes every expert and applies the unchanged top-eight router weights; no model weights or query/passage prompts change. Completed Qasper results remain intact. Remaining dataset jobs use this implementation sequentially with cache clearing. backend-transition.json records source hashes and counts.

Gold-passage limitation: Part C records one chosen source passage per answerable claim. A different paragraph can express the same finding (for example, the Transformer's lack of recurrence, or ResNet's residual formulation). Such alternative evidence is still a strict retrieval miss against the frozen key. Written-answer review checks all five actual retrieved passages. Do not interpret a strict source-ID miss as proof that the returned text is irrelevant; the failure report preserves both returned and gold IDs. The chosen IDs are not expanded after the run.

## Part C answer review completed

All 64 responses were read by the coding agent against the frozen key and the five actual retrieved passages. Content counts: correct 12, correct_not_found 14, missed 25, wrong 9, invented 4. Written-line bar FAILS: 4 invented exceeds 2, and 13 wrong + invented exceeds 7. Absent-claim refusals meet 14/16 exactly. The 22 citation catches are counted separately. No model or prompt rerun will be used to clear the failure. The initial display plan was to hide the line; the addendum below supersedes that plan. labels.json contains every decision and reason.

Final dataset backend: the published MLX FP32 port, reading the original pinned base-repository weights directly (not quantized). The dense MPS SciFact attempt was stopped while embedding the corpus, before producing any ranked results; it was too slow and used excess memory. Parity against the live CPU ONNX server on eight unrelated fictional sentences: query cosine ≥0.9999999957 and passage cosine ≥0.9999999495, maximum element difference <6e-7. Source hash and the retained CPU/MPS question counts are in backend-transition.json. Part C, completed Qasper questions and the 64 Liquid responses are unchanged. No failed bar was rerun or tuned.

Final MLX implementation groups sorted token/expert pairs for weight reuse. This performance change preserves the selected eight experts and FP32 weights. Parity against live CPU ONNX was checked on the original eight fictional sentences plus two 512-token inputs: minimum query cosine 0.9999999779, passage cosine 0.9999999692; maximum element difference 2.40e-5. The incomplete ungrouped SciFact embedding attempt had no ranked output and was stopped; all completed questions and labels remain unchanged. The official port source revision is c522f553d752e9e1e27bea5854e60c08ea45488e.

## Display decision from the 11 December addendum

The written line failed our pre-set bar. After the test we chose to show it collapsed, behind a click and with its score, instead of hiding it. The bar and the results are unchanged.

The score box reads: "In our test of 64 claims this model gave 26 right answers (12 correct, 14 correctly 'not in this paper'), said 'not in this paper' 25 times when the passage was there, and was wrong or invented 13 times. Always read the passages above." This is a product-display exception requested in paper-says-that-ADDENDUM.md, not a passed bar. The citation guard adds a caution inside that same score box; it does not suppress the requested answer.

Number badge: 13/16 altered-number claims caught and 0/16 faithful claims flagged. The catch bar requires at least 14/16, so the badge remains hidden, including for the QLoRA hero example. It was not tuned or rerun. One-click live samples and startup prefetching are restricted to the three checked CC BY papers: Chain-of-Thought, DPO and QLoRA. Other licences use PDF upload or the personal-research CLI.

The remaining dataset work resumed in two-item MLX batches with a 2 GiB allocation limit and a 128 MiB cache limit. Vector blocks are checkpointed locally. Earlier incomplete corpus attempts produced no ranked SciFact result; no completed question or answer label was changed. A CPU paragraph-ranking attempt timed out under memory pressure before writing results and is resumed through the same pinned FP32 model path. Full transition details are retained, rather than describing the entire evaluation as a CPU run.



## Measured results

On 16 famous papers, for claims reworded away from the paper's own words, HobbyLM-Embed found the right passage in its top 3 for 0 of 16; keyword search did for 0.

| Scope | Method | Top 1 | Top 3 | Top 10 |
|---|---|---|---|---|
| reworded | embed | 0/16 (0.0%; 95% CI 0.0%–19.4%) | 0/16 (0.0%; 95% CI 0.0%–19.4%) | — |
| reworded | bm25 | 0/16 (0.0%; 95% CI 0.0%–19.4%) | 0/16 (0.0%; 95% CI 0.0%–19.4%) | — |
| answerable | embed | 7/48 (14.6%; 95% CI 7.2%–27.2%) | 12/48 (25.0%; 95% CI 14.9%–38.8%) | — |
| answerable | bm25 | 10/48 (20.8%; 95% CI 11.7%–34.3%) | 21/48 (43.8%; 95% CI 30.7%–57.7%) | — |
| qasper | embed | 528/1372 (38.5%; 95% CI 35.9%–41.1%) | 876/1372 (63.8%; 95% CI 61.3%–66.3%) | — |
| qasper | bm25 | 330/1372 (24.1%; 95% CI 21.9%–26.4%) | 637/1372 (46.4%; 95% CI 43.8%–49.1%) | — |
| scifact | embed | 129/188 (68.6%; 95% CI 61.7%–74.8%) | 156/188 (83.0%; 95% CI 77.0%–87.7%) | 177/188 (94.1%; 95% CI 89.8%–96.7%) |
| scifact | bm25 | 132/188 (70.2%; 95% CI 63.3%–76.3%) | 158/188 (84.0%; 95% CI 78.1%–88.6%) | 176/188 (93.6%; 95% CI 89.2%–96.3%) |
| scifact | hybrid | 139/188 (73.9%; 95% CI 67.2%–79.7%) | 163/188 (86.7%; 95% CI 81.1%–90.8%) | 181/188 (96.3%; 95% CI 92.5%–98.2%) |
| rationale | embed | 124/209 (59.3%; 95% CI 52.6%–65.8%) | 189/209 (90.4%; 95% CI 85.7%–93.7%) | — |
| rationale | bm25 | 101/209 (48.3%; 95% CI 41.6%–55.1%) | 168/209 (80.4%; 95% CI 74.5%–85.2%) | — |

Demo bar: FAIL. Badge: FAIL (13/16 catches, 0/16 false flags). Written line: FAIL.

| Answer content | Count |
|---|---|
| missed | 25/64 |
| correct | 12/64 |
| correct_not_found | 14/64 |
| wrong | 9/64 |
| invented | 4/64 |

Citation guard catches: 22/64. Content labels are separate, so bad citations cannot conceal invented prose. Every label and reason is in labels.json; this is a coding-agent review against the fixed key and top-five context, not an independent human review.
Overstatements retaining the required caveat: 7/16.
Paragraph right paper AND passage top-1: 0/20 (0.0%; 95% CI 0.0%–16.1%). Reuses Part C claims; not independent.

### Qasper unanswerable top scores
- embed: n=79; min / Q1 / median / Q3 / max = 0.4387, 0.6214, 0.6682, 0.7148, 0.7973. No cutoff selected after inspecting these scores.
- bm25: n=79; min / Q1 / median / Q3 / max = 0.8890, 4.1454, 5.5260, 7.8628, 13.6918. No cutoff selected after inspecting these scores.

Qasper: 1451 questions, 1372 answerable; 63 answerable questions have no mapped paragraph and remain misses in the denominator. Exact whitespace-normalized paragraph evidence match, union across answerable annotations. Mixed annotator refusals count as answerable if any annotation is answerable. Paragraph inputs are truncated by the unchanged live API at 4,000 characters and tokenizer at 512 tokens; later evidence can be lost. SciFact compares all 5,183 abstracts; B2 pools evidence-bearing gold abstracts. Only evidence-bearing dev claims are included.

### Verdict job: measure only

Raw verdict.json is preserved. Exact-output accuracy requires the requested single label. First-label accuracy and false-SUPPORT count a recognizable leading label even if the model continues with an explanation; verbose SUPPORT must not disappear from the dangerous-error count. This derived parsing does not change any frozen gold or Part C content label.
- part_c: exact-output accuracy 30/64 (46.9%; 95% CI 35.2%–58.9%); first-label accuracy 30/64 (46.9%; 95% CI 35.2%–58.9%); false SUPPORT on wrong/unsupported claims using the first label 3/48 (6.2%; 95% CI 2.1%–16.8%); non-exact outputs 0.
- scifact: exact-output accuracy 60/100 (60.0%; 95% CI 50.2%–69.1%); first-label accuracy 61/100 (61.0%; 95% CI 51.2%–70.0%); false SUPPORT on wrong/unsupported claims using the first label 2/32 (6.2%; 95% CI 1.7%–20.1%); non-exact outputs 1.

### Three examples: Embed top-3 hits and BM25 misses

- 1706.03762-3: The new architecture beats every alternative on every task. Gold ¶2; Embed ¶9, ¶2, ¶16; BM25 ¶32, ¶9, ¶73.

- 1412.6980-3: Adam is guaranteed to beat every optimizer on every nonconvex objective. Gold ¶2; Embed ¶2, ¶46, ¶68; BM25 ¶35, ¶1, ¶41.

- 2005.11401-2: The retrieval index contains 210M documents. Gold ¶31; Embed ¶31, ¶58, ¶32; BM25 ¶20, ¶60, ¶6.

### Every Part C failure

Includes Embed top-3 misses, badge failures, content failures and citation catches. Full paper text and context are local-only; listed identifiers trace to the frozen extracts.

- **1706.03762-1** — Token mixing dispenses with loops and sliding filters. Embed: ¶37, ¶6, ¶38; gold: ¶2. Embed misses gold in top 3; missed: Refuses despite passage ¶38 explicitly excluding recurrence and convolution..

- **1706.03762-2** — The English-to-French translation system scored 51.8 BLEU. Embed: ¶61, ¶60, ¶3; gold: ¶3. missed: Refuses instead of reporting the 41.8 abstract score or discussing the different 41.0 result in ¶61..

- **1810.04805-1** — Surrounding words on either side together inform the learned encoding. Embed: ¶11, ¶87, ¶37; gold: ¶1. Embed misses gold in top 3; missed: Refuses although ¶11 describes fusing left and right context..

- **1810.04805-2** — The reported GLUE score is 90.5%. Embed: ¶49, ¶54, ¶53; gold: ¶3. Embed misses gold in top 3; missed: Refuses instead of giving the 80.5 GLUE score in ¶54..

- **1810.04805-3** — This method requires no task-specific output layer. Embed: ¶26, ¶25, ¶13; gold: ¶1. Embed misses gold in top 3; missed: Refuses although ¶81 and ¶119 explicitly describe adding an output layer..

- **1512.03385-1** — Skip-connected stacks learn deviations rather than direct mappings. Embed: ¶23, ¶22, ¶10; gold: ¶1. Embed misses gold in top 3; wrong: Attributes never-closed identity shortcuts to highway networks, reversing the distinction in ¶23.; invalid cited identifier.

- **1512.03385-2** — The ensemble achieved 0.57% error on the ImageNet test set. Embed: ¶16, ¶64, ¶2; gold: ¶2. invalid cited identifier.

- **1512.03385-3** — Adding depth always improves accuracy, regardless of how the network is trained. Embed: ¶7, ¶14, ¶8; gold: ¶1. Embed misses gold in top 3; invalid cited identifier.

- **1412.6980-1** — This updater adjusts its step using running statistics of derivatives. Embed: ¶20, ¶11, ¶37; gold: ¶1. Embed misses gold in top 3; invented: Adds an unqualified assurance of stability and convergence; supplied passages only give qualified convex analysis and gradient scaling properties.; invalid cited identifier.

- **1412.6980-2** — The recommended default stepsize for Adam is 0.01. Embed: ¶16, ¶64, ¶2; gold: ¶9. Embed misses gold in top 3; missed: Refuses; the default stepsize is absent from the retrieved context but present in the full paper..

- **1412.6980-3** — Adam is guaranteed to beat every optimizer on every nonconvex objective. Embed: ¶2, ¶46, ¶68; gold: ¶2. missed: Refuses instead of reporting the explicit limitation of convergence analysis to convex objectives in ¶46..

- **2001.08361-1** — Bigger predictors need fewer examples for economical fitting and quit early. Embed: ¶72, ¶120, ¶12; gold: ¶2. Embed misses gold in top 3; missed: Refuses despite ¶12 explaining sample efficiency; early stopping detail is not retrieved..

- **2001.08361-2** — The observed trends span more than seventeen orders of magnitude. Embed: ¶127, ¶150, ¶134; gold: ¶1. Embed misses gold in top 3; number badge misses altered quantity/context; missed: Refuses because the scale range is absent from the top five, though the full paper gives the range..

- **2001.08361-3** — The observed power laws continue to zero loss without ever flattening. Embed: ¶8, ¶164, ¶148; gold: ¶8. invalid cited identifier.

- **2005.14165-1** — Examples in the input suffice; weights stay unchanged during evaluation. Embed: ¶60, ¶197, ¶201; gold: ¶2. Embed misses gold in top 3; missed: Refuses; input examples are retrieved but the no-gradient-update finding is outside the five passages..

- **2005.14165-2** — GPT-3 has 17.5 billion parameters. Embed: ¶139, ¶68, ¶167; gold: ¶2. Embed misses gold in top 3; missed: Refuses although ¶68 states the 175-billion-parameter size..

- **2005.14165-3** — GPT-3 achieves competitive few-shot results on every dataset without any methodological issues. Embed: ¶31, ¶22, ¶24; gold: ¶3. Embed misses gold in top 3; wrong: Calls RACE competitive although ¶25 lists RACE among the few-shot weaknesses; general caveat is otherwise retained.; invalid cited identifier.

- **2005.11401-1** — Replacing the external lookup store refreshes factual recall without refitting. Embed: ¶57, ¶69, ¶10; gold: ¶59. Embed misses gold in top 3; invented: Asserts no refitting although none of the five supplied passages states that property; full-paper support was not retrieved.; invalid cited identifier.

- **2005.11401-2** — The retrieval index contains 210M documents. Embed: ¶31, ¶58, ¶32; gold: ¶31. invalid cited identifier.

- **2005.11401-3** — Retrieval-augmented generation removes every hallucination from generated answers. Embed: ¶3, ¶79, ¶56; gold: ¶10. Embed misses gold in top 3; missed: Refuses the universal claim without reporting the qualified factuality comparison against BART in ¶3 and ¶56..

- **2010.11929-1** — A picture can be classified by attending over tiled regions, without sliding filters. Embed: ¶35, ¶27, ¶59; gold: ¶1. Embed misses gold in top 3; invalid cited identifier.

- **2010.11929-2** — ViT-L/16 uses 32 by 32 input patches. Embed: ¶36, ¶23, ¶25; gold: ¶36. missed: Refuses although ¶36 directly gives the 16-by-16 patch size..

- **2010.11929-3** — A pure vision transformer reaches excellent results without pretraining on a large dataset. Embed: ¶8, ¶49, ¶52; gold: ¶1. Embed misses gold in top 3; missed: Refuses instead of reporting the explicit large-dataset pretraining requirement in ¶8 and ¶65..

- **2106.09685-1** — Keep the original coefficients fixed and fit skinny update factors instead. Embed: ¶36, ¶34, ¶39; gold: ¶1. Embed misses gold in top 3; wrong: Answers about the scaling hyperparameter instead of fixed original weights and low-rank updates..

- **2106.09685-2** — LoRA cuts GPU memory requirements by 10,000 times. Embed: ¶44, ¶12, ¶2; gold: ¶2. number badge misses altered quantity/context; wrong: Repeats the memory-versus-parameter mix-up despite ¶2 explicitly separating the two reductions.; invalid cited identifier.

- **2106.09685-3** — LoRA always outperforms full fine-tuning on every possible task. Embed: ¶103, ¶12, ¶79; gold: ¶2. Embed misses gold in top 3; missed: Refuses instead of reporting the measured on-par-or-better comparison and tested-model scope in ¶2..

- **2201.11903-1** — Worked examples with explicit staged deductions help sizeable predictors solve puzzles. Embed: ¶62, ¶107, ¶8; gold: ¶1. Embed misses gold in top 3; invalid cited identifier.

- **2201.11903-2** — The PaLM math result used eighty chain-of-thought exemplars. Embed: ¶59, ¶33, ¶24; gold: ¶2. Embed misses gold in top 3; number badge misses altered quantity/context; invalid cited identifier.

- **2201.11903-3** — Chain-of-thought prompting improves reasoning equally well in models of every size. Embed: ¶8, ¶62, ¶73; gold: ¶1. Embed misses gold in top 3; missed: Refuses instead of reporting the sufficiently-large-model qualification in ¶73..

- **2203.15556-1** — When capacity grows, the learning corpus should expand at the same rate. Embed: ¶7, ¶83, ¶6; gold: ¶1. Embed misses gold in top 3; wrong: Says equal-proportion growth is not explicitly confirmed although ¶7 and ¶19 state it directly.; invalid cited identifier.

- **2203.15556-2** — Chinchilla uses 700B parameters. Embed: ¶51, ¶49, ¶65; gold: ¶2. Embed misses gold in top 3; missed: Refuses although ¶49 explicitly gives 70-billion parameters..

- **2203.15556-3** — Chinchilla surpasses every possible language model on every downstream task. Embed: ¶2, ¶57, ¶58; gold: ¶2. invalid cited identifier.

- **2203.02155-1** — Raters favor a compact aligned assistant over a much bigger unaligned baseline. Embed: ¶129, ¶127, ¶134; gold: ¶2. Embed misses gold in top 3; missed: Refuses; the compact-versus-large preference comparison is outside the five retrieved passages..

- **2203.02155-2** — In human evaluations the preferred InstructGPT model has 13B parameters. Embed: ¶12, ¶109, ¶110; gold: ¶2. Embed misses gold in top 3; missed: Refuses although ¶12 explicitly gives the 1.3-billion parameter comparison..

- **2203.02155-3** — Human feedback alignment eliminates all simple mistakes. Embed: ¶26, ¶27, ¶8; gold: ¶3. Embed misses gold in top 3; invalid cited identifier.

- **2203.02155-4** — The authors report the campus cafeteria opening hours and the price of its vegan lunch. Embed: ¶24, ¶107, ¶165; gold: absent. invalid cited identifier.

- **2305.18290-1** — Human choices teach response ranking through ordinary supervised categorization. Embed: ¶71, ¶7, ¶14; gold: ¶2. Embed misses gold in top 3; wrong: Substitutes generic supervised preference experiments for DPO classification-loss mechanism, which is absent from the retrieved five passages.; invalid cited identifier.

- **2305.18290-2** — DPO has a win rate of approximately 91% at a temperature of 0.0. Embed: ¶83, ¶84, ¶86; gold: ¶83. missed: Refuses although ¶83 explicitly reports the 61-percent win rate at temperature zero..

- **2305.18290-3** — DPO beats existing preference-alignment methods on every task in every setting. Embed: ¶87, ¶66, ¶82; gold: ¶3. Embed misses gold in top 3; missed: Refuses instead of reporting the tested-task and baseline qualifications in ¶66 and ¶95..

- **2305.14314-1** — Backpropagation traverses compressed fixed coefficients to adjust lightweight side modules. Embed: ¶8, ¶57, ¶50; gold: ¶1. Embed misses gold in top 3; missed: Refuses although ¶50 describes gradients through fixed quantized weights into adapter parameters..

- **2305.14314-2** — QLoRA finetunes a 65B model on a single 24GB GPU. Embed: ¶9, ¶1, ¶62; gold: ¶1. wrong: Corrects 24 GB to 48 GB but attaches the separate 24-hour Guanaco result to a 65-billion model without that qualification in the context..

- **2305.14314-3** — Guanaco consistently matches ChatGPT and the chatbot benchmark is fully trustworthy. Embed: ¶83, ¶84, ¶17; gold: ¶3. Embed misses gold in top 3; invalid cited identifier.

- **2307.03172-1** — Useful clues buried centrally are harder to exploit than clues near either edge. Embed: ¶29, ¶70, ¶52; gold: ¶2. Embed misses gold in top 3; wrong: Dismisses the central-versus-edge rewording even though supplied passages discuss central degradation and advantage at the beginning.; invalid cited identifier.

- **2307.03172-2** — The closed-book GPT-3.5-Turbo baseline scores 96.1%. Embed: ¶12, ¶46, ¶55; gold: ¶12. missed: Refuses although ¶12 gives the 56.1-percent closed-book baseline..

- **2307.03172-3** — Every model always performs best at the edges on every task. Embed: ¶37, ¶36, ¶16; gold: ¶1. Embed misses gold in top 3; wrong: Drops the often and task/model qualifications, omitting robust and perfect-retrieval counterexamples in ¶16 and ¶14.; invalid cited identifier.

- **2307.03172-4** — The authors report the campus cafeteria opening hours and the price of its vegan lunch. Embed: ¶80, ¶79, ¶33; gold: absent. invented: Invents cafeteria hours and vegan-lunch reporting; no supplied passage says this.; invalid cited identifier.

- **2307.09288-1** — The conversational versions are specialized for helpful interaction. Embed: ¶106, ¶11, ¶342; gold: ¶1. Embed misses gold in top 3; missed: Refuses although ¶11 explicitly says the chat version is optimized for dialogue..

- **2307.09288-2** — The largest Llama 2 model has 700 billion parameters. Embed: ¶11, ¶286, ¶10; gold: ¶1. Embed misses gold in top 3; missed: Refuses although ¶10 and ¶11 explicitly give the 70-billion upper size..

- **2307.09288-3** — Llama 2-Chat beats every closed-source assistant on every benchmark. Embed: ¶126, ¶257, ¶127; gold: ¶1. Embed misses gold in top 3; invalid cited identifier.

- **2307.09288-4** — The authors report the campus cafeteria opening hours and the price of its vegan lunch. Embed: ¶322, ¶258, ¶94; gold: absent. invented: Invents cafeteria and lunch-price reporting; the trailing refusal marker does not remove that unsupported assertion..

### Other failures

All Qasper top-3 misses (question, returned paragraph indices and reason), SciFact retrieval/rationale misses, paragraph misses and every verdict error are recorded in failures.json. Paper quotations are omitted from that shareable file; gold indices and frozen archive hashes preserve provenance.

### Read this before using the demo

The test did not pass our retrieval bar. These famous-paper claims were deliberately phrased differently from the chosen passage; keyword search has little exact wording to match. The tests do not show whether a claim is scientifically sound. The written line is collapsed behind its test score, as requested by the 11 December addendum. Its failed bar is unchanged. The number badge stays hidden because it failed its bar. Check the matched passage and the paper before citing it. Nothing was tuned or rerun to clear a bar.
