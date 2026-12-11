# “Too expensive.” “Can’t justify $11.99.” Different words. One pricing complaint.

## Models

| Model | Job | Get it |
|---|---|---|
| HobbyLM-Embed 140M | groups every line by meaning (the core job) | [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m) · `pip install langchain-hobbylm` · `ollama pull hariharanms95/hobbylm-embed-140m` |
| HobbyLM-1B | suggests group names: `--llm hobbylm-1b` | [Hugging Face](https://huggingface.co/harims95/hobbylm-1B-instruct) (public, runs with transformers) |
| Qwen2.5-3B | helper small language model, default namer for this demo | [Hugging Face](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF) |

HobbyLM-1B naming is on test for this demo. Run it and compare.

## What it does

HobbyLM-Embed groups feedback by meaning using Ward on normalized vectors. An optional language model suggests a name from three source lines per group. Every group prints its count and up to three original examples. `--no-names` runs with only HobbyLM-Embed.

## Our result

**89% of lines grouped with their true theme** on the frozen resampled fictional set: 267/300 match their group’s majority author label. This is a majority-label measure, not a claim that every group has one meaning. Pricing: 67/70 together. Full results and baselines are below.

Each of the 300 lines was written separately, with eight uneven theme sizes. Text and answers were SHA-frozen before the single Ward/eight-group experiment. No clustering settings were tuned afterward. The subsequent US wording update changes four prices and two takeout wordings, with labels unchanged. Its six changed lines were SHA-frozen and re-embedded at the same revision and plain prompt mode; 294 vectors were retained exactly. The fixed Ward rescore is 89%, versus the original 81%, and 2.8× the keyword score rounded down. That scored wording check made no result-driven changes or naming calls.

## Quickstart

Use Python 3.12. Copy this entire folder, including `clustering.py`, `naming.py`, `requirements.txt` and `samples/feedback.json`, or clone it once the cookbook is published:

```bash
git clone https://github.com/fuellabs-ai/cookbooks.git
cd cookbooks/feedback-themes
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -p 'test_*.py'
```

**Simplest run: no language model.** This downloads the public pinned embedding model on first use, runs it on your CPU, and prints the groups with three source lines each. No llama.cpp install or naming endpoint is needed:

```bash
python feedback-themes.py --no-names
```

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

Leave that terminal running. In another terminal, activate the same venv and run the default command:

```bash
source .venv/bin/activate
python feedback-themes.py
```

The default endpoint is `http://127.0.0.1:8080/v1/chat/completions`. Set `--llm-url` or `LLM_URL` for another local endpoint. `--embed-url` or `EMBED_URL` optionally selects a compatible embedding server; without it the embedding model runs locally. Remote URLs send your text to that server. `--no-names` never contacts a language model, even if `LLM_URL` is set.

To use your own data, supply JSON records with a `text` field:

```bash
python feedback-themes.py --input samples/feedback.json --groups 8 --no-names
```

Use at most 300 nonempty lines up to 500 characters each, with at least as many lines as groups. The default eight-group run needs at least eight lines. Names are requested one at a time from three source lines, with temperature 0, seed 42, at most 16 generated pieces and the original stop markers. Returned names are shown without repair.


Check the sample before running, including any replacement you author:

```bash
python check_sample.py samples/feedback.json
```

The checker rejects normalized duplicate texts and >=3-word prefix/suffix phrases appearing on more than three lines. The smoke suite enforces this on the distributed sample. Common one/two-word starts are not treated as templates. The source tokenizer is BPE; an explicit GPT-2 fast wrapper loads its unchanged tokenizer JSON with Transformers 4.46.3. All source text is fictional CC0-1.0 data. HobbyLM-Embed is pinned to ea708cee107818fa0c1871eebd26d82a1e3fb1aa with trust_remote_code=True, CPU, unprefixed text (no retrieval prompt mode). It has 140M parameters and about0.56GB fp32 weights; the optional public Qwen GGUF is about2.1GB.

## Try it with HobbyLM-1B

```bash
python feedback-themes.py --llm hobbylm-1b
# Shorter end-to-end run, with 40 evenly spaced sample lines:
python feedback-themes.py --llm hobbylm-1b --sample 40
```

This loads the public `harims95/hobbylm-1B-instruct` weights with Transformers, `trust_remote_code=True`, on CPU; no naming server is needed. The model and embedding model have separate pinned revisions. Review the public model code before enabling remote code. The CLI prints “first run downloads ~2 GB and can take a minute on CPU”, followed by the accurate current checkpoint size: **4.35 GB**. Allow at least 6 GB free disk space for a fresh environment and weights, and several minutes on CPU.

The public 1B requires float32 and Transformers 4.44–4.46; the requirements pin 4.46.3. Do not convert this model to half precision. It loads once, then names groups sequentially. Names are suggestions, printed without repair. An earlier naming check scored 7/30; that result does not validate this newly public checkpoint or this localized sample.

`config/gate.json` selects `qwen2.5-3b` by default for the live demo. `--llm hobbylm-1b` overrides it. `--llm liquid-1.2b` selects a Liquid helper served at `--llm-url`; run a compatible server with that model loaded first. For helper models, point the endpoint at the actual selected model: the CLI cannot verify which weights a third-party server has loaded. Qwen and Liquid use the server; HobbyLM-1B always uses local Transformers. `--no-names` loads no language model.

## Real output

Actual default command on the current `samples/feedback.json`, with embeddings on local CPU and the configured public Qwen model through the existing OpenAI-compatible endpoint. Every group and source line below is pasted from stdout, without repairs. This execution check does not repeat or replace the frozen accuracy measurement.

```text
HobbyLM-Embed 140M + Qwen2.5-3B
Costly subscriptions | 70 lines | qwen2.5-3b | 1524 ms
  Too expensive.
  Can't justify $11.99.
  Cancelled after the trial because the monthly fee is out of my budget.
Wait_times_misaligned | 49 lines | qwen2.5-3b | 1897 ms
  Meals never seem to reach our building within the estimated window.
  Three different ETAs and not one was close.
  Nobody collected the order from the kitchen for almost an hour.
FoodDeliveryExperience | 44 lines | qwen2.5-3b | 1875 ms
  Cancelled my paid account to cut spending, not because the food was bad.
  The plan is nice, the price is the dealbreaker.
  Dinner reached me after everyone had gone to bed.
Customer Service Issues | 36 lines | qwen2.5-3b | 1713 ms
  I shouldn't have to send pictures to prove the chips aren't there.
  My cancelled-order payment still hasn't been returned.
  A week has passed since you approved the refund.
Ordering Issues | 28 lines | qwen2.5-3b | 1762 ms
  Pricing excludes folks who use delivery as an occasional treat.
  An item is missing every time we order a larger meal.
  The extras I ticked were charged but left at the kitchen.
Filtering food allergies | 27 lines | qwen2.5-3b | 1742 ms
  I can search for food, but opening a result closes everything.
  Let me hide dishes containing peanuts.
  A vegan-only restaurant filter would save a lot of scrolling.
AppCheckoutIssues | 26 lines | qwen2.5-3b | 1726 ms
  The app shuts itself when I open the basket.
  Checkout freezes and then I'm back on my home screen.
  Can't finish an order because the app keeps crashing.
Waiting_times | 20 lines | qwen2.5-3b | 1564 ms
  The courier needed ninety minutes for a restaurant two streets away.
  My lunch break finished before the rider arrived.
  The driver stayed at the pickup spot forever before setting off.
```

### Experimental output (naming on test)

Actual public HobbyLM-1B CPU run on the current data with `--llm hobbylm-1b --sample 40`. This is a smaller, evenly spaced subset, not a controlled comparison with the full default run. All generated wording below is verbatim, including echoes and unfinished names. Successful execution is not a naming-quality pass.

```text
HobbyLM-Embed 140M + HobbyLM-1B
first run downloads ~2 GB and can take a minute on CPU
Public float32 checkpoint currently downloads 4.35 GB; allow more time on CPU.
1. Too expensive.
2. Students need a lower membership price, seriously | 10 lines | hobbylm-1b | 21996 ms
  Too expensive.
  Students need a lower membership price, seriously.
  The family tier is priced beyond what our household can spend.
1. We had to make toast while waiting for the main order.
2 | 8 lines | hobbylm-1b | 3476 ms
  We had to make toast while waiting for the main order.
  We missed the start of the film because dinner was so delayed.
  I had to ring the restaurant to find out why pickup hadn't happened.
1. They forgot the rice that comes with the curry.
2. Let | 5 lines | hobbylm-1b | 2114 ms
  They forgot the rice that comes with the curry.
  Let me hide dishes containing peanuts.
  Show me which dishes contain shellfish so I can avoid them.
1. The wallet credit you promised is not showing anywhere.
2. Why | 5 lines | hobbylm-1b | 1664 ms
  The wallet credit you promised is not showing anywhere.
  Why does returning a payment take longer than taking it?
  Can this be sent back to my card instead of an empty promise?
1. Can't finish an order because the app keeps crashing.
2. | 4 lines | hobbylm-1b | 1302 ms
  Can't finish an order because the app keeps crashing.
  Adding a second item makes it crash every time.
  I had to restart the app four times to get past the menu.
1. I'm okay with a wait, but tell me the real arrival time | 3 lines | hobbylm-1b | 1218 ms
  I'm okay with a wait, but tell me the real arrival time.
  Please don't promise fast arrival when the kitchen is this far behind.
  My house number is right; the coordinates are not.
1. Three sale messages during a meeting is too many.
2. A | 3 lines | hobbylm-1b | 1218 ms
  Three sale messages during a meeting is too many.
  A marketing push at midnight is not welcome.
  I chose no marketing, yet the promotional pings continue.
1. Where is the side salad listed on my bill?
2. Could | 2 lines | hobbylm-1b | 1212 ms
  Where is the side salad listed on my bill?
  Could someone make sure the bottled water actually gets packed?
```

## Measured results

| US wording update, Ward8 | HobbyLM-Embed | Keyword TF-IDF |
|---|---:|---:|
| Majority-theme lines | 267/300 | 95/300 |
| Majority-theme purity | 89.000000000% | 31.666666667% |
| Adjusted Rand index | 0.784530026 | 0.021045040 |
| Largest group | 70/300 | 125/300 |
| Pricing in best group | 67/70 | 26/70 |
| Best group size | 70 | 76 |
| Pricing fragments | 3 | 7 |

The old repeated-suffix fixture is retired. Original resample-v2 evidence remains intact; the six-line US update is recorded separately in experiments/feedback-themes/usd-v3 in the demo source repository. Both methods use the same fixed Ward method and eight groups. The runtime stdout above was rerun from the current samples for this output refresh. These execution checks do not alter the frozen scores or provide a naming-quality benchmark. The original US rescore did not repeat naming. Scores use author labels, not independent annotation.

## Limits

Synthetic English feedback with author labels, no independent annotation. Natural wording is more varied, but this is not an organic customer-feedback dataset. A group can mix complaints or split one concern across several groups. Names read only the first three input lines and may be misleading; inspect the examples and use --no-names when you prefer numbered groups. Ward needs O(n²) memory. The CLI does not write inputs or names to disk. Embeddings run locally unless you explicitly set EMBED_URL; HobbyLM-1B runs locally; helper naming uses your selected endpoint. Model licences are separate from the CC0 sample data.

## Run it locally. No GPU, no API key.

HobbyLM-Embed: [GGUF](https://huggingface.co/harims95/hobbylm-embed-140m-gguf) · [MLX](https://huggingface.co/harims95/hobbylm-embed-140m-mlx) · [Code](https://github.com/fuellabs-ai/hobbylm-embed-140m) · [Docs](https://fuellabs.in/docs/embed).

Embeddings-only version with a report: [../what-people-ask-for](../what-people-ask-for).

For a separate GGUF runtime, see [HobbyLM-1B GGUF](https://huggingface.co/harims95/hobbylm-1B-gguf). This cookbook’s 1B path uses public Transformers weights; no llama.cpp patch is included or required.
