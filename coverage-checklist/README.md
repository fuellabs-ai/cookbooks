# One storm. Two losses. Which clauses apply?

**HobbyLM-Embed found the deciding section in the top three for 94.9% of held-out losses** (37 of 39). Review the exact policy text for each loss before signing. This tool never approves or denies a claim.

## Run on a laptop

Use Python 3.12 in the extracted coverage-checklist folder.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

The first run downloads [public model weights and code](https://huggingface.co/harims95/hobbylm-embed-140m/tree/ea708cee107818fa0c1871eebd26d82a1e3fb1aa) at revision `ea708cee107818fa0c1871eebd26d82a1e3fb1aa`. The loader trusts code from that revision. It uses a GPT-2 tokenizer override and may print a tokenizer class warning. Inference runs locally on CPU. No API key or model server is needed.

## Sample output

```text
Water came up through the basement drain and ruined the rug.
H15 Water backup endorsement
We cover up to $5,000 of interior damage from sewage or water reversing through a drain or from sump pump failure. The flood exclusion still applies.
H06 Burst pipes and appliance leaks
We cover damage to floors, walls or furniture from a sudden escape of water from indoor plumbing or a household appliance. Repair of the failed part is excluded.
H11 Slow leaks and rot exclusion
Repeated seepage, decay and mold from long-term moisture are excluded. A damp area of unknown origin requires a cause and timeline review.
[ ] Human sign-off after full policy review

A tree came down on the carport and crushed the posts.
H04 Falling trees and branches
We cover physical damage to a house, garage or carport struck by a falling tree or limb. Clearing a tree that hits no structure is excluded.
H05 Wind and hail
We cover a storm that tears off siding, shatters windows or damages roofing with wind or hail. Roof settlement follows H16.
H10 Earth movement exclusion
There is no coverage for earthquake damage, landslides, sinkholes or soil movement that cracks a foundation.
[ ] Human sign-off after full policy review

```

## Try a different loss

```bash
python run.py --claim A05
python run.py --notes notes.txt --policy policy.txt
```

Use H01 through H20 or A01 through A20. For your own example use one short loss per line in notes.txt. Put one section per line in policy.txt with a unique ID, heading and exact text separated by vertical bars, for example `P3 | Wind | We cover broken windows caused by wind.` Choose the applicable policy yourself. Long inputs can be truncated by the model. The search returns the nearest sections even when none apply. Check the entire policy and all endorsements.

## Reproduce the retrieval test

Run `python run.py --test`. It verifies the frozen checksums first. All 40 fictional claims and both fictional US policies were written for this demo. Eight claims were reserved for development. The 32 held-out claims contain 39 separately keyed loss lines. Each method ranks the same 20 headings and bodies within the applicable policy. Embed uses normalized query and passage vectors. BM25 uses lowercase word tokens.

| Method | Hit@3 | Hit@1 |
| --- | --- | --- |
| HobbyLM-Embed | 37/39 (94.9%) | 30/39 (76.9%) |
| BM25 | 27/39 (69.2%) | 20/39 (51.3%) |

Both missed animal contact and internal engine failure in the top three. These results measure section retrieval only. The answer key and plan document the separate labeling experiment. Automated labels failed the release criteria and are omitted from this workflow.
