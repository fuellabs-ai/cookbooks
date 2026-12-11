# Stop pasting client files into ChatGPT

## Models

| Model | Role | Get it |
|---|---|---|
| HobbyLM-Embed 140M | Finds and ranks source passages on CPU | [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m) · `pip install langchain-hobbylm` · `ollama pull hariharanms95/hobbylm-embed-140m` |
| HobbyLM-1B | On test; this script does not support `--llm hobbylm-1b` | [Public weights](https://huggingface.co/harims95/hobbylm-1B-instruct) |
| Liquid LFM2.5-1.2B | Optional drafts; failed the frozen drafting bar | [Public weights](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct) |

HobbyLM-1B is on test, not used for answers here.

Find the source across a fictional case folder on your own laptop.
Read both files before drawing a conclusion.

This example keeps file-qualified clause identifiers, ranks passages with HobbyLM-Embed, and shows the source file and page. Optional written answers are untrusted: the drafting model failed its frozen bar. This is a retrieval experiment, not legal advice.

[Live demo](https://fuellabs.in/embedtools/case-folder)

## Models and sizes

HobbyLM-Embed: 140M parameters (36M active excluding embeddings), about 0.56 GB fp32; pinned revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, CPU. Optional Liquid LFM2.5-1.2B-Instruct Q8_0: about 1.25 GB. No helper is required to retrieve and quote passages.

## Run it on your laptop

```bash
git clone https://github.com/fuellabs-ai/cookbooks.git
cd cookbooks/show-me-where/examples/case-folder
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python case_folder.py samples/Appointment.txt samples/Reply.txt "What does the employee say was in the copied folder?"
python -m unittest discover -p 'test_*.py'
```

The pinned model downloads on first use. The script runs on CPU. Optionally set `EMBED_URL` to an existing embedding endpoint; then the text leaves your laptop for that endpoint. For experimental drafts, start your own llama.cpp Liquid endpoint and pass `--explain`; `LLM_URL`, `LLM_MODEL` and `LLM_KEY` configure it. The normal retrieval path needs no helper. Nothing is uploaded unless you choose a remote endpoint.

## Measured results

| Frozen fictional test | HobbyLM-Embed | BM25 |
|---|---:|---:|
| Gold passage in top five | 30/36 | 27/36 |
| Complete cross-file retrieval | 3/9 | 5/9 |

Paired retrieval difference interval: −5.6 to 22.2 percentage points. The finding bar failed. Liquid: 27 right, 4 partly right, 13 wrong, 1 invented out of 45; complete file-qualified citations 1/45. Qwen: 19 right, 4 partly right, 21 wrong, 1 invented; citations 5/45. Neither helper passed the drafting bar. Full provenance and denominators: [RESULTS.md](RESULTS.md).

## Limits

All case documents are fictional. Author labels and grades are not independent legal review. Similarity does not establish truth or who wins. Cross-file evidence may be incomplete. Text PDFs only; scans require separate OCR. Source pages and passages must be read. Keep private material on a local endpoint.

## Real CPU quickstart output

[Live demo](https://fuellabs.in/embedtools/case-folder)

Executed locally on 11 December 2026 with the fictional samples. HobbyLM-Embed ran on CPU through an explicitly configured tunnel endpoint; the normal script default runs the pinned model locally. No helper was needed for this retrieval run. No benchmark or frozen score was rerun.

```bash
python case_folder.py samples/Appointment.txt samples/Reply.txt "What does the employee say was in the copied folder?"
```

```text
Closest sections (HobbyLM-Embed):
  §f2:1.1 (samples/Reply.txt, page 1)  The employee denies taking customer records and says the copied folder contained public product brochures.
  §f2:2.2 (samples/Reply.txt, page 2)  The employee states that the storage device was used during an authorised presentation.
  §f2:1.6 (samples/Reply.txt, page 1)  This copy is maintained for the administrative record. The receiving office shall enter correspondence in the inward register and verify enclosures against the index. References to payment, admission, notice, records, medical review, employment, time and supporting evidence in this paragraph describe routine processing only. No finding on disputed facts, entitlement, causation or liability is expressed. The original signatory retains the source record; production of this copy is without prejudice to verification of the originals.
  §f2:1.5 (samples/Reply.txt, page 1)  This copy is maintained for the administrative record. The receiving office shall enter correspondence in the inward register and verify enclosures against the index. References to payment, admission, notice, records, medical review, employment, time and supporting evidence in this paragraph describe routine processing only. No finding on disputed facts, entitlement, causation or liability is expressed. The original signatory retains the source record; production of this copy is without prejudice to verification of the originals.
  §f2:2.5 (samples/Reply.txt, page 2)  This copy is maintained for the administrative record. The receiving office shall enter correspondence in the inward register and verify enclosures against the index. References to payment, admission, notice, records, medical review, employment, time and supporting evidence in this paragraph describe routine processing only. No finding on disputed facts, entitlement, causation or liability is expressed. The original signatory retains the source record; production of this copy is without prejudice to verification of the originals.
Ctrl+F for your words: "employee" in 3 sections, "say" in 0 sections, "copied" in 1 sections, "folder" in 1 sections
```

For an existing model server, set `EMBED_URL` to its `/api/embed` endpoint. Endpoint values come from your environment, never the script. This sends text to that endpoint. Otherwise the pinned Sentence Transformers model loads on CPU.

Run the model-free smoke test:

```bash
python -m unittest discover -p 'test_smoke.py'
```

The fictional `samples/` files are included for this exact run. Outputs are source passages and identifiers, not a correctness guarantee.

## Run it locally. No GPU, no API key.

HobbyLM-Embed: [Hugging Face (Sentence Transformers)](https://huggingface.co/harims95/hobbylm-embed-140m) · [GGUF](https://huggingface.co/harims95/hobbylm-embed-140m-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-embed-140m-mlx) · [Ollama](https://ollama.com/hariharanms95/hobbylm-embed-140m) · [LangChain](https://pypi.org/project/langchain-hobbylm/) · [Code](https://github.com/fuellabs-ai/hobbylm-embed-140m) · [Docs](https://fuellabs.in/docs/embed).

HobbyLM-1B: [Hugging Face](https://huggingface.co/harims95/hobbylm-1B-instruct) · [GGUF](https://huggingface.co/harims95/hobbylm-1B-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-1B-mlx) · [Code](https://github.com/fuellabs-ai/hobbylm-1b).
