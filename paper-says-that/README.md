# You cited it. Did the paper actually say that?

## Models

| Model | Role | Get it |
|---|---|---|
| HobbyLM-Embed 140M | finds and ranks source passages for your claim | [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m), `pip install langchain-hobbylm`, `ollama pull hariharanms95/hobbylm-embed-140m` |
| HobbyLM-1B | On test for wording hints and optional source-grounded answers; not used for answers | [Public weights](https://huggingface.co/harims95/hobbylm-1B-instruct) |
| Liquid LFM2.5-1.2B | Optional local CLI writer | [Public weights](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct) |
| Qwen2.5-3B-Instruct | Web helper: wording hints and optional source-grounded answers | [Public weights](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) |

HobbyLM-1B has not passed this demo's live check. This recipe does not offer a `--llm hobbylm-1b` switch.

Fix the citation before you publish.

![Does the paper actually say that?](card.png)

One in four citations in top science journals doesn't back up the claim it's attached to. Check yours before your reviewer does. This figure comes from a sample of 250 citations, not all scientific literature ([Smith & Cumberledge, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7655756/)).

<sub>Embedding task: passage retrieval for claims</sub>

Read source passages for a claim, including when the wording differs. The script fetches arXiv papers for personal research or reads your text PDFs locally. It prints paper, section, page when available, and the closest passage. It provides no scientific verdict.

## Who this is for

- **The PhD student before a deadline.** Document: related-work draft. Moment: checking citations remembered from an abstract. Worry: the cited finding has a caveat.
- **The reviewer following a reference.** Document: the cited paper. Moment: checking whether a sentence matches its citation. Worry: searching the PDF takes too long.
- **The writer using an AI literature summary.** Document: the linked paper. Moment: before repeating a confident claim. Worry: the link exists but the passage says something else.
- **The newsletter writer or journalist.** Document: an original study. Moment: quoting a percentage or efficiency claim. Worry: a parameter reduction is being repeated as a memory reduction.

## What is in this folder

- `check_claims.py`: local CLI, under 150 lines.
- `arxiv_fetch.py`: shared polite reader and extraction logic.
- `paper_checks.py`: numeric comparison; no LLM.
- `citations.py`: validates cited identifiers.
- `gate.json`: measured display gates, not precomputed answers.
- `examples/`: authored claims and two draft paragraphs; no paper text.
- `walkthrough.ipynb`: LoRA example, then the measured Qasper result. The page leads with the separate frozen QLoRA misquote: "QLoRA finetunes a 65B model on a single 24GB GPU."
- `RESULTS.md`: fixed bars, measured results, limitations and failure summaries.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python check_claims.py 2305.14314 --claim "QLoRA finetunes a 65B model on a single 24GB GPU."
python check_claims.py 1706.03762 1810.04805 1512.03385 1412.6980 2001.08361 --claims examples/paragraph-1.txt
python check_claims.py draft.pdf --claims related-work.txt
```

Internet is needed to fetch arXiv. Requests use one connection, a generic User-Agent, at least 15 seconds between requests, and no retries. Text remains in memory. No paper files ship in this recipe. This local reader is for personal research; it must not be repurposed as an unrestricted paper-content server. The web route refuses papers without a redistribution licence. Read the [arXiv API terms](https://info.arxiv.org/help/api/tou.html), [robots guidance](https://info.arxiv.org/help/robots.html) and [bulk guidance](https://info.arxiv.org/help/bulk_data.html). Credit the paper and link back to its arXiv abstract page.

## Optional Liquid line

```bash
llama-server -hf LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q8_0 --port 8792 --n-gpu-layers 0
python check_claims.py 2305.14314 --claims examples/qlora.txt --explain
```

`LLM_URL` defaults to `http://127.0.0.1:8792/v1/chat/completions`; `LLM_MODEL` defaults to `local`; `LLM_KEY` is optional. Nothing leaves the laptop unless `LLM_URL` points to a cloud API. The writer uses the unchanged document-answer system prompt at temperature zero. The written-line bar failed. The 11 December addendum chooses a collapsed, scored disclosure on the page; `--explain` is the corresponding explicit CLI action and prints that score before the answer. An unknown section adds a citation caution. The original bars and labels remain unchanged.

## How well it works

On 16 famous papers, for claims reworded away from the paper's own words, HobbyLM-Embed found the right passage in its top 3 for 0 of 16; keyword search did for 0.

| Test | Embed top 3 | BM25 top 3 |
|---|---|---|
| Reworded famous-paper claims | 0/16 | 0/16 |
| Qasper test evidence | 876/1372 | 637/1372 |
| SciFact dev abstracts | 156/188 | 158/188 |

Number badge: 13/16 altered quantities caught; 0/16 faithful claims flagged. Written lines: 13/64 wrong or invented; 14/16 absent claims correctly refused. Retrieval bar failed; this build is for local review. Badge hidden after its failed bar; writer collapsed behind its score after the failed bar.

Qasper/SciFact may have been seen in training; membership is unknown. Results mix CPU ONNX and parity-checked FP32 MPS/MLX implementations for runtime reasons; these are quality results, not CPU timings. This CLI uses pinned Sentence Transformers on CPU; its chunking for arXiv is shared with the test, but floating-point ranks can differ near ties. The paragraph cutoff 0.680 comes from another recipe and is not calibrated for papers. Read [RESULTS.md](RESULTS.md) for intervals, every Part C failure, key limitations and verdict errors. Detailed benchmark records stay in Fuel Labs Tools experiments/paper-says-that/.

## Try it in Colab

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fuellabs-ai/cookbooks/blob/main/paper-says-that/walkthrough.ipynb)

The notebook clones `fuellabs-ai/cookbooks`, main branch, when run outside this folder. This local branch is unpublished; review it locally first. Paper quotations are omitted from saved outputs to keep paper text out of the repository. Run without `--ids-only` locally to read matched passages.

## What it doesn't do

It cannot establish whether a study is sound or a claim is scientifically correct. It does not detect nonexistent papers. It retrieves passages, which may omit a caveat or refer to the wrong finding. The numeric code matches quantities, not the meaning or units of a research claim; it can miss LoRA's trainable-parameters versus memory mix-up. A valid citation ID does not ensure faithful prose.

In literature reviews on 42 topics with 636 citations, 55% of GPT-3.5 citations and 18% of GPT-4 citations were fabricated. Among real citations, 43% and 24% had substantive errors ([Walters & Wilder, 2023](https://www.nature.com/articles/s41598-023-41032-5)). GPTZero reported at least 100 hallucinated citations among 4,841 scanned NeurIPS 2025 papers ([GPTZero](https://gptzero.me/news/neurips/)). This recipe checks supplied papers; it does not reproduce those audits.

## Model and licences

`harims95/hobbylm-embed-140m`, revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, `trust_remote_code=True`. Questions use `prompt_name="query"`; passages use `prompt_name="passage"`. The default sequence length is 512 tokens. No paper text, Qasper data or SciFact data is distributed here. Model and code licences remain separate from each paper's licence.

## Models and CPU setup sizes

HobbyLM-Embed 140M (36M active excluding embeddings), approximately 0.56 GB fp32, pinned to the revision above. Optional Liquid LFM2.5-1.2B-Instruct Q8_0 is approximately 1.25 GB. The helper is not needed to retrieve passages.

## Real CPU quickstart output

[Live demo](https://fuellabs.in/embedtools/paper-says-that)

Executed locally on 11 December 2026 with the fictional samples. HobbyLM-Embed ran on CPU through an explicitly configured tunnel endpoint; the normal script default runs the pinned model locally. No helper was needed for this retrieval run. No benchmark or frozen score was rerun.

```bash
python check_claims.py samples/paper.txt --claim "The fictional scheduler completed the synthetic batch in twelve seconds."
```

```text
The fictional scheduler completed the synthetic batch in twelve seconds.
  paper.txt | Uploaded text | f1:¶1 | page unavailable | 
  FICTIONAL SAMPLE — Juniper Queue experiment The fictional Juniper Queue experiment tested a local task queue on a laptop CPU. The benchmark used forty thousand synthetic messages with fixed payload sizes. Under this workload the scheduler completed the batch in twelve seconds. There were no network requests and no production messages in the benchmark. These results apply only to the synthetic benchmark. They do not establish that the scheduler is faster for every workload. The team did not test long-running jobs, network delays or multi-machine deployments. All names, timings and
  Number badge withheld: failed frozen test.
```

For an existing model server, set `EMBED_URL` to its `/api/embed` endpoint. Endpoint values come from your environment, never the script. This sends text to that endpoint. Otherwise the pinned Sentence Transformers model loads on CPU.

Run the model-free smoke test:

```bash
python -m unittest discover -p 'test_smoke.py'
```

The fictional `samples/` files are included for this exact run. Outputs are source passages and identifiers, not a correctness guarantee.

## Run it locally. No GPU, no API key.

[Hugging Face (Sentence Transformers)](https://huggingface.co/harims95/hobbylm-embed-140m) · [GGUF](https://huggingface.co/harims95/hobbylm-embed-140m-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-embed-140m-mlx) · [Ollama](https://ollama.com/hariharanms95/hobbylm-embed-140m) · [LangChain](https://pypi.org/project/langchain-hobbylm/) · [Code](https://github.com/fuellabs-ai/hobbylm-embed-140m) · [Docs](https://fuellabs.in/docs/embed)

HobbyLM-1B: [weights](https://huggingface.co/harims95/hobbylm-1B-instruct) · [GGUF](https://huggingface.co/harims95/hobbylm-1B-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-1B-mlx) · [Code](https://github.com/fuellabs-ai/hobbylm-1b).
