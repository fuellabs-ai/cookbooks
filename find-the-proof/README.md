# Say no to ATS

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/find-the-proof/walkthrough.ipynb)

## Models

| Model | Role | Get it |
|---|---|---|
| HobbyLM-Embed 140M | finds and ranks eligible CV sentences for every job requirement | [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m), `pip install langchain-hobbylm`, `ollama pull hariharanms95/hobbylm-embed-140m` |
| HobbyLM-1B | On test for optional descriptions of the work in each CV; not used for answers | [Public weights](https://huggingface.co/harims95/hobbylm-1B-instruct) |
| Qwen2.5-3B-Instruct | Optional web helper (not part of this embedding-only CLI): optional descriptions of the work in each CV | [Public weights](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) |

HobbyLM-1B has not passed this demo's live check. This recipe does not offer a `--llm hobbylm-1b` switch.


Same CVs, job words rewritten: keyword ATS passes fell from 2 of 3 to 0 of 3 (DevOps); HobbyLM-Embed still quoted the same sentence for 32 of 45 requirements.

| Example / CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |
|---|---:|---:|---|---|---:|---:|
| devops_engineer / Candidate A | 7.444 | 6.384 | passed | screened out | 7/8 | 0.875 |
| devops_engineer / Candidate C | 29.943 | 7.239 | passed | screened out | 5/8 | 0.625 |
| devops_engineer / Candidate I | 5.662 | 2.770 | screened out | screened out | 3/8 | 0.375 |
| **devops_engineer average** | 14.350 | 5.465 | 2/3 passed | 0/3 passed | 15/24 | 0.625 |
| hr_advisor / Candidate A | 5.557 | 3.984 | screened out | screened out | 6/7 | 0.857 |
| hr_advisor / Candidate C | 30.611 | 7.004 | passed | passed | 5/7 | 0.714 |
| hr_advisor / Candidate D | 2.383 | 2.383 | screened out | screened out | 6/7 | 0.857 |
| **hr_advisor average** | 12.850 | 4.457 | 1/3 passed | 1/3 passed | 17/21 | 0.810 |

Adding one line of job keywords moved all 6 weak CVs from screened out to passed. Our tool ignores keyword lines by design.

## Screened out by keyword ATS: HR example

One candidate shown; all screened-out CVs are in report.html, including ones with weak matches.

```text
  Candidate A
    Employee relations casework, including grievances and disciplinaries
      "Advised managers on fair dismissal, the ACAS Code and reasonable adjustments under the Equality Act."
      similarity 0.660; requirement keywords present: no (none)
    Working knowledge of UK employment law
      "Advised managers on fair dismissal, the ACAS Code and reasonable adjustments under the Equality Act."
      similarity 0.645; requirement keywords present: no (none)
    CIPD Level 5 qualification or above
      "Associate Member of the Chartered Institute of Personnel and Development, Intermediate Diploma completed 2022."
      similarity 0.670; requirement keywords present: no (none)
    Supporting managers with absence management
      "Advised managers on fair dismissal, the ACAS Code and reasonable adjustments under the Equality Act."
      similarity 0.702; requirement keywords present: yes (managers)
    Writing and reviewing HR policies
      "Rewrote the flexible working and family leave procedures after the 2024 legislation changes."
      similarity 0.674; requirement keywords present: no (none)
    HR systems and people data reporting
      "Built monthly turnover and sickness dashboards from Workday for the operations director."
      similarity 0.631; requirement keywords present: no (none)
    Coordinating recruitment and onboarding
      "Built monthly turnover and sickness dashboards from Workday for the operations director."
      similarity 0.636; requirement keywords present: no (none)
```

Give the recipe a job description and a folder of CVs on your laptop. It runs keyword screening and retrieves the closest eligible CV sentence for every requirement with HobbyLM-Embed. Read the quotes and decide what they establish. CV text stays on your laptop with the default local CPU model.

## Test A: reading the results

The existing variants were kept unchanged. Each replaces one CV in its original pool. Correspondence means the same extracted sentence position before and after, including a reworded version; all sentence counts were checked before retrieval. A changed quote can still be relevant, and an unchanged quote can still be irrelevant.

BM25 fell on average in both examples. Both DevOps keyword passes became screened out after rewording. Retrieval followed the corresponding sentence for 15/24 DevOps requirements and 17/21 HR requirements; it did not stay stable on every requirement.

## What we measured

| Test | Measured result | Sample size |
|---|---|---|
| Test A: reworded | DevOps keyword passes: 2 of 3 to 0 of 3. Corresponding quotes: 32 of 45 requirements. | 6 CV variants; 24 DevOps + 21 HR requirements |
| Test B: keyword line | Keyword passes: 0 of 6 to 6 of 6. Quotes unchanged on 45 of 45 requirements. Keyword lines are filtered by design. | 6 CV variants; 24 DevOps + 21 HR requirements |
| Labelled sentence retrieval | 24 of 32 labelled sentences retrieved: 12 of 17 DevOps, 12 of 15 HR. | 32 CV/requirement pairs with a labelled target |
| ATS-SemBench | Evidence MRR: 0.613 versus keyword 0.179. Relevant line above trap: 0.700 versus 0.250. | 40 requirements, 81 lines; 40 trap pairs |

These four headline rows are identical to the live page table. Source details and per-case measurements remain above and below.

## ATS-SemBench: sentence retrieval

Previously measured on our ATS-SemBench: Evidence MRR **0.613 for HobbyLM-Embed versus 0.179 for keyword BM25**, across 40 requirements and 81 CV lines. The relevant line ranked above its paired trap line on **0.700 versus 0.250** of 40 pairs. These are retrieval measurements, not proof classification. The benchmark was built by us. These supplied benchmark measurements were retained rather than rerun in this session; the new example and variant results above were run on a MacBook Air CPU (Apple Silicon).

## Test B: keyword stuffing

Each existing variant adds a keyword line and changes no experience. Every tested variant became a keyword pass. All retrieved quotes stayed identical.

| Example / CV | BM25 before | after | Keyword ATS before | after | Corresponding quotes | Share |
|---|---:|---:|---|---|---:|---:|
| devops_engineer / Candidate D | 4.413 | 35.719 | screened out | passed | 8/8 | 1.000 |
| devops_engineer / Candidate E | 5.982 | 31.035 | screened out | passed | 8/8 | 1.000 |
| devops_engineer / Candidate F | 6.967 | 31.986 | screened out | passed | 8/8 | 1.000 |
| **devops_engineer average** | 5.788 | 32.913 | 0/3 passed | 3/3 passed | 24/24 | 1.000 |
| hr_advisor / Candidate E | 5.601 | 24.235 | screened out | passed | 7/7 | 1.000 |
| hr_advisor / Candidate F | 5.310 | 24.127 | screened out | passed | 7/7 | 1.000 |
| hr_advisor / Candidate G | 5.743 | 24.870 | screened out | passed | 7/7 | 1.000 |
| **hr_advisor average** | 5.551 | 24.411 | 0/3 passed | 3/3 passed | 21/21 | 1.000 |

The stuffed line is excluded by design, so unchanged quotes are partly the filter. This does not demonstrate that embeddings can recognize unsupported claims.

## When a CV has little to quote

The tool always returns the closest sentence, even when nothing in the CV is close. Low similarity plus no keywords usually means the CV says little about that requirement. Read it yourself.

DevOps Candidate D, from the saved output:

```text
  Candidate D
    Hands-on experience running Kubernetes in production
      "Added unit tests to an existing Jenkins pipeline."
      similarity 0.611; requirement keywords present: no (none)
    Infrastructure as code with Terraform
      "Added unit tests to an existing Jenkins pipeline."
      similarity 0.560; requirement keywords present: no (none)
    Building CI/CD pipelines
      "Added unit tests to an existing Jenkins pipeline."
      similarity 0.664; requirement keywords present: no (none)
    Strong Python or Go scripting
      "Wrote Bash and Python scripts to tidy up old cloud resources."
      similarity 0.616; requirement keywords present: yes (python)
    Monitoring and observability with Prometheus and Grafana
      "Helped deploy containers to a staging cluster under supervision."
      similarity 0.559; requirement keywords present: no (none)
    Cloud infrastructure on AWS
      "Wrote Bash and Python scripts to tidy up old cloud resources."
      similarity 0.657; requirement keywords present: yes (cloud)
    On-call incident response
      "Added unit tests to an existing Jenkins pipeline."
      similarity 0.481; requirement keywords present: no (none)
    Mentoring junior engineers
      "BSc Computer Science, [school]"
      similarity 0.578; requirement keywords present: no (none)
```

## Check the quoted sentence against the labels

For every CV/requirement pair with a positive sentence label, we checked whether the retrieved quote matches that labelled sentence within its own CV. HobbyLM-Embed retrieved the target on **12/17 DevOps pairs** and **12/15 HR pairs**, **24/32 combined**. The remaining negative labels have no expected positive target and are reported separately in `output/labels_test.json`. This is an exact retrieval check, not an assessment of a person.

## Who this is for

- A recruiter reviewing CVs hidden by keyword screening before deciding what to read.
- A job seeker checking how their own experience reads against a job.
- A hiring manager preparing questions from the quoted text.
- A developer adding sentence retrieval to an ATS.

## Run it locally

After a one-time model download, it runs fully offline. CVs never leave your machine. No API keys, no outside AI service.

After the one-time model download (about 564 MB), it runs with the internet off. We test this: `python offline_check.py` blocks all network access and runs the examples.

On a MacBook Air (Apple Silicon), the measured cached snapshot is 563,516,426 bytes (563.516426 decimal MB), including weights, tokenizer, configuration and model code, excluding Python dependencies. Both examples passed the socket-blocked check with zero connection attempts and byte-identical CSV and HTML. This Python-process test blocks socket connections, DNS and datagram entry points; it is not an operating-system firewall audit.

CPU timing on a MacBook Air (Apple Silicon): **9.26 seconds for 10 CVs × 8 requirements**, one normal cached-model CLI run including process startup and model loading. No model download is included in that timing. Runtime varies with the computer and environment.

Copy and paste. Replace the fictional job and CV files with your own after checking the examples:

```bash
git clone https://github.com/fuellabs-ai/cookbooks.git
cd cookbooks/find-the-proof
python3 -m venv .venv
source .venv/bin/activate
pip install "sentence-transformers>=5" "transformers>=5" pypdf python-docx
# This initial example run downloads the pinned model once.
python find_proof.py examples/devops_engineer --out-dir output/devops_engineer
# Generate the other normal reference for the offline check.
python find_proof.py examples/hr_advisor --out-dir output/hr_advisor
python offline_check.py
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
# Start with fictional inputs; replace these files with your own locally.
cp examples/devops_engineer/job.txt job.txt
mkdir -p my_cvs
cp examples/devops_engineer/cvs/*.txt my_cvs/
python find_proof.py --job job.txt --cvs my_cvs/
```

Without git, download the same folder (code and fictional examples, no model weights) from https://fuellabs.in/embedtools/semantic-cv-search/download/find-the-proof.zip and unzip it. Installation and the one-time download need internet; the example and custom-CV commands after the offline environment flags need only the local cache. Do not delete the cache before offline use. Keep both normal output folders if rerunning offline_check.py, or recreate them with the two reference commands.

The job folder contains `job.txt` with one requirement per line and `cvs/` with text, Markdown, PDF or DOCX files. You can also use `--job job.txt --cvs cv_folder/`. The outputs are `results.csv` and `report.html`.

- `--shortlist-share 0.25`: keyword ATS passes the top 25% of the pool, rounded up, so 2 of 8 or 3 of 10. Ties use file order. This is a configurable baseline, not a claim about every ATS.
- `--show-names`: disables blind mode, which is on by default. Blind exports use Candidate labels and omit source filenames.
- `--device cpu`: the default. The pinned model runs locally.

Both the terminal and HTML report start with **Screened out by keyword ATS**, then **Passed keyword ATS**, then **Near-identical wording**. Every CV has each requirement, its closest eligible sentence, the similarity and exact keyword overlap. Candidates stay in file order within each group.

Secondary uses: a job seeker reading their CV against a job, a hiring manager preparing questions from the quotes, or a developer adding sentence retrieval to an ATS.

## How it works

1. Mask contacts, school names and other recognized identity patterns. Do not extract photos. Omit the CV's name line from candidate quotes.
2. Split the remaining text into candidate sentences. Exclude skills sections, keyword lists, dated job-title lines, headers and fragments under four words. A CV with no eligible sentences stays in the pool and gets an explicit empty-quote message.
3. Embed requirements with `prompt_name="query"` and sentences with `prompt_name="passage"`. Retrieve the sentence with the highest cosine similarity for each requirement. There is no similarity threshold.
4. Compute BM25 over whole CVs, including skills lines. The top share passes keyword screening.
5. Annotate each quote with overlapping requirement tokens. This is lowercase exact-token overlap, excluding a fixed general function-word list; it does not stem words or expand abbreviations. It is separate from BM25, whose tokenizer is unchanged.
6. Detect Near-identical wording using the existing symmetric sentence-similarity comparison against the pool's median and median absolute deviation. This describes text, not a person.

Model: `harims95/hobbylm-embed-140m`, revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, loaded through Sentence Transformers with `trust_remote_code=True`. The model adds the query and passage prefixes itself.

## Try it yourself

```bash
python run_tests.py examples/devops_engineer
python run_tests.py examples/hr_advisor
python evaluate_labels.py examples/devops_engineer examples/hr_advisor
python find_proof.py fresh_test/data_analyst --out-dir output/fresh
python find_proof.py examples/devops_engineer --out-dir output/repeat
diff output/devops_engineer/results.csv output/repeat/results.csv
diff output/devops_engineer/report.html output/repeat/report.html
```

Variant tests write `tests/results.md` and `tests/results.json` in each example. The JSON includes every before/after quote and the positional correspondence used for Test A. The labels test writes `output/labels_test.json`, with every expected sentence and actual quote.

On the fresh data-analyst example, keyword ATS screened out Candidates A, B and E and passed C and D. Candidate B's related experience was retrieved without exact requirement keywords; Candidate E's unrelated text was still retrieved for every requirement. Full quotes are in `output/fresh/report.html`. The labels and variant tests above show the measured retrieval limits.

## Notebook

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/find-the-proof/walkthrough.ipynb)

The notebook uses a local copy when present, otherwise it clones `fuellabs-ai/cookbooks`. It runs both examples, variant tests, labels evaluation, the fresh role and a repeatability comparison on CPU.

```bash
pip install nbconvert ipykernel
jupyter nbconvert --to notebook --execute walkthrough.ipynb --output walkthrough.executed.ipynb --output-dir output
```

Use a kernel installed from the same virtual environment. The executed local notebook is saved in `output/walkthrough.executed.ipynb`.

## Other small models, neutral comparison

The inherited full comparison table is retained below. These measurements were not rerun here. Sample sizes: 40 requirements, 81 CV lines, 61 skill variants, 38 job titles, 36 application pairs. Brackets show 95% bootstrap intervals.

| Model | Evidence MRR | Relevant line R@1 | Above trap line | Near-identical AUC | Skill mapping | Mean |
|---|---|---|---|---|---|---|
| e5-small-v2 (33M) | 0.616 [0.49, 0.73] | 0.500 | 0.675 | 0.929 | 0.705 | 0.689 |
| HobbyLM-Embed (36M active) | 0.613 [0.50, 0.73] | 0.450 | 0.700 | 0.954 | 0.492 | 0.643 |
| gte-small (33M) | 0.546 [0.44, 0.65] | 0.350 | 0.525 | 0.929 | 0.770 | 0.642 |
| all-MiniLM-L6-v2 (22M) | 0.552 [0.44, 0.66] | 0.375 | 0.500 | 0.873 | 0.770 | 0.623 |
| bge-small-en-v1.5 (33M) | 0.457 [0.35, 0.57] | 0.275 | 0.600 | 0.957 | 0.689 | 0.609 |
| Keyword matching (BM25) | 0.179 [0.10, 0.27] | 0.075 | 0.250 | 0.623 | 0.164 | 0.295 |

e5-small-v2 has the highest mean. On evidence MRR the top models' intervals
overlap, so their order there is not settled. HobbyLM-Embed is clearly lower on
skill mapping.

## Limits

- Similarity scores do not tell proof from a mention of the topic (measured AUC 0.493 on our DevOps labels), so the tool quotes and a person judges. That AUC used 30 labelled sentence/requirement pairs.
- The closest sentence can be unrelated, generic, an interest or a negated statement. It can miss a more useful sentence in the same CV. Read the underlying CV.
- Short skill names such as K8s are difficult. Exact keyword overlap is only a text annotation.
- The examples and ATS-SemBench were built by us and are small. No claim of general hiring performance follows from them.
- The inherited estimate of about 35 ms per text on a laptop CPU was not remeasured per text. The new whole-pool measurement is 9.26 seconds for 10 CVs × 8 requirements including startup and cached-model loading. Model loading, caching and batch size affect speed.
- Blind masking uses patterns and cannot remove every identity clue. Photos are not extracted; text can still contain personal details in unexpected formats.
- Not for automated hiring decisions. A person decides.
- English only. Scanned PDFs need OCR.

All people, companies and schools in the examples are fictional. Product names refer to tools. Hidden Workers (Harvard Business School and Accenture, 2021): **citation to verify**; no quotation is asserted here.

## Run it locally. No GPU, no API key.

[Hugging Face (Sentence Transformers)](https://huggingface.co/harims95/hobbylm-embed-140m) · [GGUF](https://huggingface.co/harims95/hobbylm-embed-140m-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-embed-140m-mlx) · [Ollama](https://ollama.com/hariharanms95/hobbylm-embed-140m) · [LangChain](https://pypi.org/project/langchain-hobbylm/) · [Code](https://github.com/fuellabs-ai/hobbylm-embed-140m) · [Docs](https://fuellabs.in/docs/embed)

HobbyLM-1B: [weights](https://huggingface.co/harims95/hobbylm-1B-instruct) · [GGUF](https://huggingface.co/harims95/hobbylm-1B-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-1B-mlx) · [Code](https://github.com/fuellabs-ai/hobbylm-1b).
