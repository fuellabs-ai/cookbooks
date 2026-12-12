# “No results” can hide products you already stock.

Basic keyword search returned nothing for **89 of 90 TEST shopper queries (98.9%)** in our fictional store. HobbyLM-Embed found a keyed product in the top five for **64/90 (71.1%)**. That missed the original 75% gate; the owner approved shipping this demo at 71%, transparently, as an exception for this demo only. The frozen benchmark was not rerun or retuned.

Real pasted output, public pinned weights on CPU:

```text
Query: warm boots for shoveling the driveway
Keyword search: 0 results
HobbyLM-Embed: top 5
  P037 | 0.693 | Snowpath Insulated Boot / Sand
  P039 | 0.690 | Snowpath Insulated Boot / Clay
  P040 | 0.679 | Snowpath Insulated Boot / Ink
  P002 | 0.675 | Shift Cushion Walker / Sand
  P036 | 0.675 | Snowpath Insulated Boot / Slate
```

This is DEV Q015. The default query and the web page's chips use DEV questions. One successful example does not replace the full TEST results below.

## Run locally

Python 3.12 and a laptop CPU. Internet is needed to install packages and download public model weights the first time. No GPU or API key.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python smoke_test.py
python index.py
python search.py "warm boots for shoveling the driveway"
```

Real index output:

```text
Indexed 300 fictional products.
```

The index is a local NumPy archive, `catalog-index.npz`, with product text, passage vectors, model revision and the source CSV hash. Indexing runs in batches of 32. Run index.py again when product content changes. Each search encodes the query fresh. Price is displayed in USD but is excluded from retrieval; price limits are not enforced.

With cached weights, `HF_HUB_OFFLINE=1 python search.py "raise my computer so I don't hunch"` runs offline. The CLI has no inference API endpoint. Your CSV and query stay local; the initial dependency and public-model downloads use internet, with no product text sent for inference.

For your own catalog:

```bash
python index.py --csv my-products.csv --output my-products.npz
python search.py "something for a cold morning" --index my-products.npz
python search.py "an easy way to carry a pet bowl" --index my-products.npz --json
```

CSV headers: `name,description` plus optional `price`. Quoted commas and multiline descriptions work. The sample also has an optional `attributes` JSON column so its passage text exactly matches the original benchmark's name + description + serialized attributes. Your CSV does not need that column. Product IDs are assigned in CSV order.

## The model and the two searches

Public weights: [harims95/hobbylm-embed-140m](https://huggingface.co/harims95/hobbylm-embed-140m), 140M parameters, CPU, pinned revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`. The custom model code requires `trust_remote_code=True`. Products use passage mode; queries use query mode. Unit-vector cosine ranks the five closest catalog rows, with original catalog order for ties.

The live keyword baseline requires every non-stopword alphanumeric query token in the product text, without stemming or synonyms. Its zero-result rate is measured before any fallback. The BM25 comparison is a separate frozen lexical baseline, using rank-bm25 defaults; it returns five items even at zero score. Neither method is presented as every store's search implementation.

## Frozen results, unchanged

| Method | TEST Hit@5 | TEST Hit@1 | TEST zero-result rate |
|---|---:|---:|---:|
| HobbyLM-Embed | 64/90 (71.1%) | 46/90 (51.1%) | — |
| BM25 | 26/90 (28.9%) | 23/90 (25.6%) | — |
| Keyword AND | 1/90 (1.1%) | 1/90 (1.1%) | 89/90 (98.9%) |

DEV: 30 questions. Embed Hit@5 80%, Hit@1 66.7%; BM25 23.3% for both; keyword 0% for both, with a 100% zero-result rate.

The requested headline uses rounded-down framing: “HobbyLM-Embed put the right product in the top five 71% of the time, 2.4x more than keyword search (BM25).” The underlying Hit@5 ratio is 64/26 = 2.4615..., shown as 2.4x. The original 75% gate is not changed; evaluation/metrics.json retains `ship: false` from that original decision, and evaluation/exception.json records the later owner-approved exception. This authorization applies only to this demo.

## Five saved unseen questions

These were authored and frozen after the original benchmark, then run once during that earlier test. They were not rerun for shipping. Four of five found a keyed product in the top five; three found one first.

| ID | Query | Hit@5 | Hit@1 |
|---|---|---|---|
| U6 | A gift for someone who needs light while fixing a tent after sunset | Yes | Yes |
| U7 | I finish work at dawn and need my room dark enough to sleep | No | No |
| U8 | What could help plant tiny flowers in a narrow pot? | Yes | Yes |
| U9 | Answer a text outside in January without taking off my gloves | Yes | No |
| U10 | My neck aches from looking down at my notebook computer | Yes | Yes |

The saved rankings, unseen key and SHA-256 manifest are included in evaluation/. This diagnostic does not replace TEST accuracy.

## Limits

The catalog is 300 fictional US English products: 60 functional families with five finish/color variants each. Both questions for a family regard all five variants as relevant. These are correlated synthetic products, not 300 independent shopping needs. The 120 queries split by family into 30 DEV and 90 TEST. No real brands or shopper logs were used. There are no measured sales, conversion or abandonment gains.

Twenty-six TEST questions missed a relevant product in the top five. `evaluation/misses.json` preserves those misses. Nearest products can be unrelated; similarity is not confidence. This is catalog discovery, not sizing, stock, checkout, safety advice, exact variant selection or price filtering. Check the product description.

The problem fact is documented with its exact Baymard quote in evaluation/FACTS.md. It concerns recovery from empty searches, not this model's performance.

## Verification

A fresh Python 3.12 environment installed the pinned requirements. The default catalog indexed and a real DEV search ran on CPU. Search also ran offline with cached weights. `pip check` passed. The verification venv was deleted afterward.

Actual model-free smoke output:

```text
........
----------------------------------------------------------------------
Ran 8 tests in 0.008s

OK
```

The sample's 300 passage strings were checked for exact equality with the frozen catalog, without rerunning the benchmark. Smoke tests also cover quoted/multiline CSV, missing fields, optional and invalid prices, keyword semantics, stable cosine order and revision mismatch rejection.

## Files

- `index.py`: embed product CSV and save a local index.
- `search.py`: query to keyword results and Embed top five.
- `catalog.py`: CSV validation, public CPU encoder and ranking.
- `samples/products.csv`: the fictional catalog with optional attribute metadata.
- `requirements.txt`, `smoke_test.py`: pinned packages and model-free checks.
- `evaluation/`: original frozen retrieval and unseen evidence plus the separate ship exception.

The optional web preview sends query and uploaded catalog text to its server. Use this local cookbook for private data. Feedback: [cookbook issues](https://github.com/fuellabs-ai/cookbooks/issues).
