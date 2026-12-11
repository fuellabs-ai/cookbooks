# Frozen case-folder protocol

All data is fictional and authored by the coding agent. Manual grading is by the coding agent, not an independent lawyer. No legal outcome will be judged.

Implementation choices fixed before runs: use complete per-file Python split() output unchanged; locate output tokens in source in order, skipping heading/number tokens, to map gold overlap and starting page. Numbered substantive facts have separate boilerplate clauses. Preserve page markers if the splitter includes them. Prefix title and optional heading as specified. BM25 lowercase \w+ tokens and defaults; ranking ties retain passage input order. Ctrl+F uses the page's STOP and boundary semantics exactly, unranked. Corpus order is sorted filename then splitter order. One complete original word overlap is a hit. Cross-file completeness requires at least one hit per needed file. Bootstrap percentile intervals use numpy default_rng(20261209), 1000 resamples over eligible questions, also within type. No abstention gate for retrieval. CPU float32 embeddings, four threads, batch 16. All raw outputs retained without retries to improve content.

LLMs run sequentially, context 8192, one slot, seed 20261209, temperature 0, max_tokens 120 and native GGUF chat templates. Raw and server-cleaned answers retained; manual grades judge displayed cleaned answer. Server cleanup removes appended NOT IN THE DOCUMENT case-insensitively and applies the <15-character rule. Automatic echo uses case-insensitive word tokens and any 12-word window from a single handed passage. Number/date check uses exact digit/date tokens, excluding file:clause citation strings, against the handed texts; cited numeric IDs are references, not substantive numbers. Citation grade requires an explicit file-qualified ID handed to the model and overlapping gold; cross-file questions require correct citations for both needed files. Manual categories: invented for material unsupported assertions; wrong for contradiction, irrelevant response or incorrect refusal; partly right for supported but incomplete answers; right for a supported answer addressing the frozen key fact. Absent answers are graded refused or answered anyway separately; an accurate refusal is right for the overall 45 denominator. A model qualifies at >=32/45 right (70%), <=2 invented, and >=2/3 absent refusals in EACH folder. If both qualify choose lower median request time. No retuning after results.

## Metrics and bars copied from brief

## Step 2: finding (no LLM)

For each question, search **all passages of all files in that folder together.**

**Hit rule:** a returned passage overlaps an answer span by at least one complete word.

Metrics, for the 36 questions that have answers. Use 95% bootstrap intervals, 1,000 resamples over questions, seed 20261209.
- **Hit@1, Hit@3 and Hit@5** for Embed and BM25.
- **Right file in the top 5:** the share of questions where at least one top-5 passage comes from an answer file.
- **Cross-file complete@5:** for `cross_file` questions, the share where **every** needed file has a hit in the top 5.
- **By type:** Hit@5 split by `reworded`, `cross_file` and `direct`.
- **Ctrl+F any-hit,** with the average number of passages it returns. It is unranked, so don't present it as top-5.
- **Paired difference Embed − BM25 at Hit@5,** with an interval.
- **Time:**
  - how long Embed takes to embed a whole folder on CPU;
  - how long each question takes;
  - CPU model and thread count.

**Pass bar (fixed):** Embed Hit@5 ≥ **80%**, and the paired Embed − BM25 Hit@5 interval stays **above zero**.

## Step 3: answering (LLM)

For all 45 questions, give each LLM Embed's top 5 passages and the exact prompt above.

**Automatic checks:**
- treat as "not found" anything under 15 characters after removing `NOT IN THE DOCUMENT`; this is the live server's rule;
- **echo:** 12 or more consecutive words copied from one passage is a fail;
- **invented-fact check:** every number and date in the answer must appear in the 5 passages.

**Hand check** of all 90 answers (45 × 2 models). You are the coding agent, so say so in the report. Grade against `key_fact`:
- right / partly right / wrong / invented;
- for `absent` questions: correctly refused / answered anyway;
- whether the cited `[file:id]` is a correct passage.

**Pass bar (fixed):** a model may write draft answers on the page only if **at least 70% are right**, **at most 2 of 45 are invented**, and **at least 2 of 3 absent questions per folder** are refused.
- If both pass, prefer the faster one.
- If neither passes, the page shows passages only, with "draft answers in testing".
- Report both models in full either way, with the median seconds per answer.


## Frozen SHA-256 hashes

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
