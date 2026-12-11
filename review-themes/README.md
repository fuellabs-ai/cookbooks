# Your Yelp rating dropped to 3.5. 70 reviews say the food was cold. No two say it the same way.

## Models

| Model | Job | Get it |
|---|---|---|
| HobbyLM-Embed 140M | groups every review by meaning and picks a real representative (the core job) | [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m) · `pip install langchain-hobbylm` · `ollama pull hariharanms95/hobbylm-embed-140m` |
| HobbyLM-1B | suggests group names: `--llm hobbylm-1b` | [Hugging Face](https://huggingface.co/harims95/hobbylm-1B-instruct) (public, runs with transformers) |
| Qwen2.5-3B | helper small language model, default namer for this demo | [Hugging Face](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF) |

HobbyLM-1B naming is on test for this demo.

## What it does

For the fictional Maple & Ember Kitchen in Austin, HobbyLM-Embed groups reviews by meaning using fixed Ward clustering, then picks each group’s real review nearest its centroid. A small language model suggests a separate name. Names are cleaned for display; the original reviews remain unchanged. These are fictional examples, not reviews copied from a business.

The worked example is “Cold by the time it came.”, “Lukewarm.”, “The fries were dead.”. These reviews landed together. Their Embed-picked representative is “Even the center of the baked dish had gone lukewarm.” Read the whole group before deciding what to fix. This sample does not support an upfront performance claim or multiplier.

## Quickstart

Use Python 3.12. Copy this whole folder, including `config/`, `samples/` and the sibling Python modules. Once published:

```bash
git clone https://github.com/fuellabs-ai/cookbooks.git
cd cookbooks/review-themes
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -p 'test_*.py'
python review-themes.py --no-names
```

`--no-names` loads only the public embedding model and prints each group’s real representative plus up to three original reviews. No naming server is needed.

## Try it with HobbyLM-1B

```bash
python review-themes.py --llm hobbylm-1b
# A shorter deterministic subset, with the same fixed group count:
python review-themes.py --llm hobbylm-1b --sample 40
```

First run downloads ~4.4 GB of public weights; can take several minutes on CPU.

This loads public `harims95/hobbylm-1B-instruct` through Transformers with `trust_remote_code=True`, pinned to `0506eed260c353a259712705fa2eb11662f1f0ac`, float32, CPU. Review the public model code before running it. Requirements pin Transformers 4.46.3, compatible with this checkpoint, and use the low-memory loader. Naming is on test; successful execution is not a naming-quality pass. No private weights or patched build is required.

## Default helper: Qwen2.5-3B

**Optional names: public Qwen on stock llama.cpp.** On macOS install the unpatched stock binary:

```bash
brew install llama.cpp
```

On Linux, build the stock `llama-server` target with CMake and a C++ compiler:

```bash
git clone https://github.com/ggml-org/llama.cpp.git
cmake -S llama.cpp -B llama.cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build llama.cpp/build --target llama-server -j2
```

Use `llama.cpp/build/bin/llama-server` instead of `llama-server` in the command below if you built from source. Download only the public [Qwen Q4_K_M file](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/blob/main/qwen2.5-3b-instruct-q4_k_m.gguf), about 2.1 GB. The URL pins the public repository revision:

```bash
mkdir -p models
curl -fL \
  https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/7dabda4d13d513e3e842b20f0d435c732f172cbe/qwen2.5-3b-instruct-q4_k_m.gguf \
  -o models/qwen2.5-3b-instruct-q4_k_m.gguf
llama-server \
  -m models/qwen2.5-3b-instruct-q4_k_m.gguf \
  --host 127.0.0.1 --port 8080 -ngl 0 -t 4 -c 4096 --jinja
```

Leave that terminal running. In another terminal, activate the same venv and run the default command (the model comes from `config/gate.json`):

```bash
source .venv/bin/activate
python review-themes.py
```

The default endpoint is `http://127.0.0.1:8080/v1/chat/completions`. Set `--llm-url` or `LLM_URL` for another local endpoint. `--embed-url` or `EMBED_URL` optionally selects a compatible embedding server; without it the embedding model runs locally. Remote URLs send your text to that server. `--no-names` never contacts a language model, even if `LLM_URL` is set.

## Your own reviews

```bash
python review-themes.py --input reviews.txt --no-names
python review-themes.py --input reviews.csv --text-column review --rating-column stars --low-stars
python review-themes.py --input samples/reviews.json --groups 8
python check_sample.py samples/reviews.json
```

Paste one review per line or separate blocks with blank lines in a text file. CSV review and optional rating columns are configurable. `--low-stars` keeps detected one- and two-star reviews. The script has no review-count cap; Ward uses quadratic memory. `--sample N` takes evenly spaced rows without shuffling. `--vectors` can read saved vectors matching the selected input order exactly. Rating filters and subsets must match the supplied vectors too.

The default comes from `config/gate.json`. `--llm hobbylm-1b` uses local public Transformers weights; `--llm qwen2.5-3b` or `--llm liquid-1.2b` uses an OpenAI-compatible endpoint, which must actually serve the selected helper. `--llm-url` / `LLM_URL` selects that endpoint. `--embed-url` / `EMBED_URL` optionally selects an embedding endpoint; otherwise embeddings run locally. Remote endpoints receive your text. The CLI does not save inputs or names. `--no-names` contacts no language model.

The embedding model is pinned to `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`, CPU, plain unprefixed text with normalized output. Its unchanged BPE tokenizer JSON is loaded through a GPT-2 fast wrapper for compatibility with Transformers 4.46.3. Naming reads the same first three source lines, with the frozen short-name prompt and a 16-piece generation limit. Every group heading is a real centroid-nearest source review. Suggested names are sentence-cased, underscores and hyphens replaced with spaces, and trailing punctuation dropped; empty suggestions are omitted.

## Real output from the final data

Fresh temporary copy and isolated venv; embeddings ran on local CPU. The Qwen helper used the existing OpenAI-compatible endpoint serving the public model. These are execution checks, not new accuracy experiments.

```text
HobbyLM-Embed 140M + Qwen2.5-3B
Most typical review (picked by HobbyLM-Embed): Even the center of the baked dish had gone lukewarm.
Suggested name: Temperature descriptors
64 reviews | qwen2.5-3b | 1185 ms
  Cold by the time it came.
  Lukewarm.
  The fries were dead.
Most typical review (picked by HobbyLM-Embed): Our order arrived without the appetizer.
Suggested name: Waittimeslong
61 reviews | qwen2.5-3b | 1557 ms
  There was no steam coming off anything in the package.
  Lunch arrived after my break ended.
  We waited almost ninety minutes for two simple entrees.
Most typical review (picked by HobbyLM-Embed): The pasta was a different recipe from the one on my receipt.
Suggested name: Microwaveable sandwiches
49 reviews | qwen2.5-3b | 1633 ms
  Had to microwave it.
  Not a warm bite in the entire takeout bag.
  I wanted a hot sandwich, not something chilled.
Most typical review (picked by HobbyLM-Embed): We stood at pickup for almost an hour after arriving on time.
Suggested name: Waitlist pain
34 reviews | qwen2.5-3b | 1599 ms
  Our reservation time came and went before anyone seated us.
  The pickup estimate was half an hour too optimistic.
  An empty dining room and still a huge wait.
Most typical review (picked by HobbyLM-Embed): The response to a simple request was unnecessarily rude.
Suggested name: Unwelcoming service
28 reviews | qwen2.5-3b | 1527 ms
  Our server vanished when we needed to settle the bill.
  The host was openly hostile.
  A polite question got a sarcastic response.
Most typical review (picked by HobbyLM-Embed): I shouldn't need to return to pick up something already paid for.
Suggested name: Wait time complaints
25 reviews | qwen2.5-3b | 1826 ms
  I paid for a cooked lunch, not leftovers to reheat.
  Can someone be honest about the wait before we pay?
  It took too long to get the bill after we'd finished.
Most typical review (picked by HobbyLM-Embed): I don't mind paying well, but this meal wasn't good value.
Suggested name: Meal value mismatch
20 reviews | qwen2.5-3b | 1483 ms
  Extra sauce was charged but not supplied.
  We left hungry after an expensive meal.
  A tiny portion doesn't justify that bill.
Most typical review (picked by HobbyLM-Embed): The table hadn't been cleaned before we sat down.
Suggested name: Restaurant etiquette
19 reviews | qwen2.5-3b | 1809 ms
  Had to chase the host twice before getting a table we'd booked.
  Please make sure every purchased item actually leaves the kitchen.
  Asking for utensils should not earn a rude remark.
```

### Experimental output (naming on test)

Actual public HobbyLM-1B CPU run with `--sample 40`. Successful execution does not mean the names are good. The 1B mostly echoed examples instead of suggesting theme names; its naming status remains experimental.

```text
HobbyLM-Embed 140M + HobbyLM-1B
First run downloads ~4.4 GB of public weights; can take several minutes on CPU.
Most typical review (picked by HobbyLM-Embed): I wanted a hot sandwich, not something chilled.
Suggested name: 1. cold by the time it came. 2. i wanted a hot
8 reviews | hobbylm-1b | 26719 ms
  Cold by the time it came.
  I wanted a hot sandwich, not something chilled.
  Only the packaging seemed to have kept any warmth.
Most typical review (picked by HobbyLM-Embed): I unpacked dinner and realized the dessert wasn't there.
Suggested name: 1. fries tasted fine once i put them in the oven myself
7 reviews | hobbylm-1b | 19059 ms
  Fries tasted fine once I put them in the oven myself.
  Dinner showed up ready for reheating rather than eating.
  I unpacked dinner and realized the dessert wasn't there.
Most typical review (picked by HobbyLM-Embed): Nobody took our order until we'd been sitting there for ages.
Suggested name: 1. nobody took our order until we'd been sitting there for ages
6 reviews | hobbylm-1b | 7518 ms
  Nobody took our order until we'd been sitting there for ages.
  I watched several orders leave while mine seemed forgotten.
  The meal took ages despite us ordering the simplest dishes.
Most typical review (picked by HobbyLM-Embed): Can someone be honest about the wait before we pay?
Suggested name: 1. can someone be honest about the wait before we pay? 2
6 reviews | hobbylm-1b | 5800 ms
  Can someone be honest about the wait before we pay?
  I ended up canceling plans while waiting for lunch.
  Why accept reservations if tables aren't ready anywhere near the time?
Most typical review (picked by HobbyLM-Embed): The response to a simple request was unnecessarily rude.
Suggested name: 1. the employee told us to stop complaining. 2. the response to
5 reviews | hobbylm-1b | 2172 ms
  The employee told us to stop complaining.
  The response to a simple request was unnecessarily rude.
  The server laughed at us instead of answering.
Most typical review (picked by HobbyLM-Embed): The delivery fees made an ordinary meal poor value.
Suggested name: 1. we left hungry after an expensive meal. 2. the delivery fees
4 reviews | hobbylm-1b | 2424 ms
  We left hungry after an expensive meal.
  The delivery fees made an ordinary meal poor value.
  Not worth the money we spent, honestly.
Most typical review (picked by HobbyLM-Embed): The combo had no drink in the bag.
Suggested name: 1. the combo had no drink in the bag. 2. the salad
2 reviews | hobbylm-1b | 2094 ms
  The combo had no drink in the bag.
  The salad add-on was missing from the pickup bag.
Most typical review (picked by HobbyLM-Embed): Ordered a veggie burger and got beef.
Suggested name: 1. ordered a veggie burger and got beef. 2. ord
2 reviews | hobbylm-1b | 2069 ms
  Ordered a veggie burger and got beef.
  Ordered gluten-free but was handed the regular one.
```

## Measured results

The preceding fixed result was Embed 209/300 (69.666667%) versus TF-IDF 90/300 (30%). The US wording pass changed 32 lines, frozen before inference. Only those vectors were regenerated; 268 were retained exactly. The pinned model revision, plain prompt mode, Ward implementation and eight groups did not change. This was one rescore, with no resampling, tuning or post-result data changes.

| US wording pass, Ward8 | HobbyLM-Embed | TF-IDF |
|---|---:|---:|
| Majority-theme lines | 204/300 | 86/300 |
| Majority-theme score | 68% | 28.666667% |
| Adjusted Rand index | 0.441031825 | 0.021357209 |
| Largest group | 64/300 | 78/300 |
| Cold food together | 55/70 | 20/70 |
| Best cold-food group total | 64 | 78 |
| Cold-food fragments | 4 | 7 |

Source: `experiments/review-themes/us-v4/` in the demo source repository. `metrics.json` contains all per-line assignments. Earlier evidence remains intact in `resample-v2` and `usd-v3`. The grouping score is below the display bar, so there is no upfront model percentage or multiplier. Runtime checks above do not replace or repeat the scored experiment.

## Limits

Fictional English reviews with author labels, not organic customer data or independent annotation. Groups may merge different concerns or split one concern. The most typical review is representative of the vectors, not a diagnosis or guarantee about every review. The language model sees only three examples and can suggest a poor name or mix languages. The source review remains the heading. Ratings are detected with heuristics. Review the source comments before acting. The sample is CC0-1.0; model licenses are separate.

## Run it locally. No GPU, no API key.

HobbyLM-Embed: [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m) · [GGUF](https://huggingface.co/harims95/hobbylm-embed-140m-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-embed-140m-mlx) · [Ollama](https://ollama.com/hariharanms95/hobbylm-embed-140m) (`ollama pull hariharanms95/hobbylm-embed-140m`) · [LangChain](https://pypi.org/project/langchain-hobbylm/) (`pip install langchain-hobbylm`) · [Code](https://github.com/fuellabs-ai/hobbylm-embed-140m) · [Docs](https://fuellabs.in/docs/embed).

HobbyLM-1B: [Hugging Face](https://huggingface.co/harims95/hobbylm-1B-instruct) · [GGUF](https://huggingface.co/harims95/hobbylm-1B-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-1B-mlx) · [Code](https://github.com/fuellabs-ai/hobbylm-1b).
