# Seen this failure before?

The fix is in last year’s work orders. In different words.

HobbyLM-Embed found a matching order in the top three for **36 of 40 held-out faults (90%)** in our fictional data. Describe a fault, retrieve three historical symptom passages, and read their recorded repairs.

Real output from a fresh Python 3.12 environment, public model weights, CPU:

```text
Searched 400 fictional work orders.
WO-15010 | Conveyor 3 | similarity 0.776
  Symptom: Repeat call: Conv3 squeeling first thing; motor overload kicked
  Recorded fix: Replaced the drive-end bearing and aligned the pulley.
WO-15002 | Conveyor 3 | similarity 0.768
  Symptom: conv3 squeeling first thing; motor overload kicked
  Recorded fix: Replaced the drive-end bearing and aligned the pulley.
WO-15006 | Conveyor 3 | similarity 0.757
  Symptom: Found: Conv3 squeeling first thing; motor overload kicked
  Recorded fix: Replaced the drive-end bearing and aligned the pulley.
Similar history does not establish the cause of this fault.
```

## Run it on your laptop

Python 3.12, enough disk space for the Python packages and model download, and internet for the first model download. No GPU or API key. The model has 140 million parameters. Download size varies by cached weight format; no model weights are included in this ZIP.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python smoke_test.py
python search.py --fault "conveyor 3 squeals on startup then trips"
```

To use your own work orders:

```bash
python search.py --csv my-orders.csv --fault "truck starts slowly with a good battery"
python search.py --csv my-orders.csv --fault "pump shaft leaks" --json
```

CSV headers: `id,symptom,fix` plus optional `asset`. Quoted commas and multiline symptoms are supported. IDs must be unique. No real customer or employee names. The local script sends no work-order or fault text to a model service. The first run downloads model files from Hugging Face; later runs can use cached weights offline with `HF_HUB_OFFLINE=1`.

## How it works

Public model: [harims95/hobbylm-embed-140m](https://huggingface.co/harims95/hobbylm-embed-140m), revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, explicitly on CPU. The pinned revision includes custom model code loaded with `trust_remote_code=True`; inspect that repository if your environment requires review of downloaded code.

Passage mode embeds `asset + newline + symptom`. Query mode embeds the new fault. Normalized cosine similarity ranks the orders at runtime. The script displays the symptom and fix from the actual source record. It does not use fix text, causes, parts or IDs to rank, and it contains no saved query results. Each CLI invocation embeds the corpus and query afresh.

The web version uses cached corpus vectors keyed by model revision and corpus SHA-256, with a fresh query embedding for every search. Uploaded corpora are embedded for that browser tab only. The page is staged locally at `/embedtools/seen-this-failure/`; this task did not publish it.

## Measured retrieval results

| Split | Method | Hit@3 | Hit@1 |
|---|---|---:|---:|
| DEV (20) | HobbyLM-Embed | 20/20 (100%) | 16/20 (80%) |
| DEV (20) | BM25 | 15/20 (75%) | 14/20 (70%) |
| TEST (40) | HobbyLM-Embed | 36/40 (90%) | 35/40 (87.5%) |
| TEST (40) | BM25 | 32/40 (80%) | 32/40 (80%) |

A hit is at least one answer-key work-order ID in the first one or three results. The frozen gate was TEST Hit@3 >=75%. BM25 used the same asset and symptom text, k1=1.5 and b=.75. No parameters were tuned. Five separately authored live-browser probes later found their match at rank one; this is a small wording check, not a new population estimate.

The answer key, reports and SHA-256 manifest are under `evaluation/`. The key was frozen before inference. Its SHA-256 is `ae12fe6b6464fb3b42b711c12aaf8ac35839f4d00eb055986fd58837dadd0d6c`.

## Limits

400 fictional US plant and truck fleet records cover 40 authored failure families, ten stylistic historical variants per family. The 60 new reports contain 20 DEV and 40 TEST queries. Related failures span the split, including TEST paraphrases of DEV families. This evaluates held-out wording, with correlated records, not unseen failure types or real maintenance performance. It cannot establish production accuracy or reduced downtime.

The closest order can still describe another cause. Similarity is not a probability. There is no calibrated not-found threshold. The script returns the closest three even for an unrelated query. Historical repairs do not diagnose a new fault or authorize maintenance. Follow your site’s procedures.

The sourced downtime figures are documented with their exact quotes in `evaluation/FACTS.md` and [Siemens’ The True Cost of Downtime 2024, page 3](https://assets.new.siemens.com/siemens/assets/api/uuid:1b43afb5-2d07-47f7-9eb7-893fe7d0bc59/TCOD-2024_original.pdf#page=3). It is Siemens’ global 2024 estimate, not a result of this demo.

## Files

- `search.py`: local CPU retrieval; CSV from `--csv`, fault from `--fault`.
- `smoke_test.py`: eight model-free parsing and ranking checks.
- `requirements.txt`: fully pinned dependencies from the successful fresh install.
- `samples/orders.csv`: 400 fictional records.
- `evaluation/`: frozen inputs, labels, plan and measured metrics.

Feedback: [fuellabs-ai/cookbooks issues](https://github.com/fuellabs-ai/cookbooks/issues).
