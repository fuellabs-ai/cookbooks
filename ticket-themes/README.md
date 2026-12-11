# Find the problem behind a support queue

| Model | Role | Get it |
|---|---|---|
| HobbyLM-Embed 140M | Groups tickets and picks a representative source ticket | [Hugging Face](https://huggingface.co/harims95/hobbylm-embed-140m), `pip install langchain-hobbylm`, `ollama pull hariharanms95/hobbylm-embed-140m` |
| HobbyLM-1B | Experimental naming with `--llm hobbylm-1b`; no passed constrained jobs in this demo | [Public weights](https://huggingface.co/harims95/hobbylm-1B-instruct) |
| Qwen2.5-3B / Liquid LFM2.5-1.2B | Optional helper suggestions, selected in config/gate.json | [Qwen](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF), [Liquid](https://huggingface.co/LiquidAI/LFM2.5-1.2B-Instruct-GGUF) |

HobbyLM-1B is on test. None of its four constrained jobs passed the frozen accuracy, validity and answer-concentration checks. This cookbook preserves its actual output. Suggested names can be inaccurate or echo the source; the main heading is always a real ticket picked by Embed.

The Northwind Pay sample contains 400 separately authored fictional tickets, including 150 checkout-outage tickets only in this week. Last week has 125 tickets; this week has 275. Both weeks are clustered jointly.

#1 this week: The purchase fails as soon as payment is submitted. — 2 last week → 133 this week (Growing)

## Quickstart

Python 3.12 on CPU. No GPU or API account is required. First use downloads the public model weights. Install the pinned, tested versions because the public 1B model requires Transformers below 4.47.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py --no-names
```

## Try it with HobbyLM-1B

```sh
python run.py --llm hobbylm-1b
```

This downloads approximately 4.4 GB of public weights and runs in float32. This can take a minute on CPU. No endpoint or private model files are needed. It prints actual experimental names and latency alongside the source heading. This is an optional reproduction, not a claim that naming passed.

## Your own tickets

```sh
python run.py --input tickets.csv --text-column subject --no-names
python run.py --last-week a.csv --this-week b.csv --text-column description --no-names
python run.py --input tickets.txt --no-names
```

CSV files need a header. Text files accept one ticket per line or blank-line-separated blocks. The laptop script has no ticket-count cap; Ward needs quadratic memory, so large exports may exceed your RAM. There is no web server and inputs stay on your computer. English only. The JSON sample's `week` field enables the same spike comparison without separate files.

A group is **New** with zero last-week tickets, **Growing** with at least twice last week's count and at least ten this-week tickets, **Shrinking** if the count falls, otherwise **Steady**. Sort New, Growing, Steady, Shrinking, then this-week count descending. These labels describe group counts, not a prediction that an incident exists.

## Optional helpers

Start a stock llama.cpp server with public Qwen2.5-3B or Liquid weights, then choose its endpoint explicitly:

```sh
python run.py --llm qwen2.5-3b --llm-url http://127.0.0.1:8080/v1/chat/completions
python run.py --llm liquid-1.2b --llm-url http://127.0.0.1:8080/v1/chat/completions
```

The default helper comes from `config/gate.json`. The startup line prints the model actually used. Helper suggestions are optional; the constrained J4 check did not establish a new naming-quality pass. `--no-names` loads no language model and makes no naming requests.

<details>
<summary>How well it works</summary>

### Frozen proof and limits

Banking77's original test split has 3,080 queries across 77 intents. Embed and TF-IDF use exactly the same Ward method at k=77 on L2-normalized input, with no smaller-k run and no tuning. Embed purity was 69.58%, TF-IDF purity 37.44%; ARI was 0.555963 versus 0.134003. These weak overall results are not headline claims. The original `card_arrival` intent was spread over three Embed groups and ten TF-IDF groups.

On the separately authored Northwind Pay sample, Embed purity was 90.5%. The largest outage group contains 132 of the 150 planted outage tickets and three other tickets, including two from last week. It ranks first as Growing; the pre-registered “New #1” criterion was not met. The sample is deliberately separable and is not a production benchmark. Do not tune k, rewrite tickets or try another seed to improve this frozen result.

HobbyLM-1B job accuracy: routing 20%, urgency 62.5%, title selection 42.5%, constrained naming 0%. It passed no job. Each had 40 frozen items; Qwen and Liquid received the same items. A pass required accuracy >=75%, invalid output <=10%, and no answer >60%. Title-choice gold uses the author's frozen preference rank among the three centroid-nearest tickets. Naming uses a narrow preregistered keyword rubric plus formatting and echo rejection; it can reject reasonable paraphrases. Authored labels are not independent expert annotation. These results describe one run on this sample.

[Banking77 / PolyAI](https://huggingface.co/datasets/PolyAI/banking77), CC BY 4.0; [paper](https://arxiv.org/abs/2003.04807). Northwind Pay tickets are entirely fictional. The web page's supporting facts and experiment artifacts accompany the demo; this folder runs independently.

</details>

## Verify

```sh
python check_sample.py samples/tickets.json
python -m unittest discover -p 'test_*.py'
```

Model revisions are pinned in `run.py` and `naming.py`. A saved-vector file is accepted only when its exact text-sequence hash matches; edited text requires fresh embedding. The sample has no real customer data.

## Real fresh-install output

The first five printed lines from `python run.py --llm hobbylm-1b`, on CPU with the public pinned weights. The echoed name is preserved.

```text
HobbyLM-Embed 140M + hobbylm-1b
Public HobbyLM-1B weights; this can take a minute on CPU. Experimental output follows.
Most typical ticket: The purchase fails as soon as payment is submitted.
Growing | 2 last week -> 133 this week | 135 tickets
Suggested name: 1. the purchase fails as soon as payment is submitted. 2. my shopping payment is refused before completion | hobbylm-1b | 17124 ms
```
