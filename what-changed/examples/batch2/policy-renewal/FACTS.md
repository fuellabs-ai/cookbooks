# Sources and measured claims

Verified December 12, 2026.

## Problem quote

> Insurers may change policy terms at renewal, but they must notify you first.

Source: NAIC
URL: https://content.naic.org/article/consumer-insight-your-annual-insurance-check
Publication/modified date: January 1, 2011. Accessed December 12, 2026.

The before/after block is fictional input from `car-cover`, not a reported real-world incident. Exact inputs and answer keys are retained in `experiments/what-changed-policy-renewal`.

## Measured evidence

Frozen results: `experiments/what-changed-policy-renewal/metrics.json`, `raw.json`, and `RESULTS.md`.
HobbyLM-Embed caught 12/15 meaning changes; same-meaning false alarms 0/6; review pairs 11; word-diff edited clause occurrences 36; numeric catches 4/4. These counts are not reading-time measurements.

No language model is used. Shared helper check failed; no domain-specific helper pass exists. No performance claim from a test below 75% is shown up front. Threshold 0.85, floor 0.74, model limit 512 tokens, input limit 20,000 characters and upload limit 15 MB are configuration, not measured accuracy.

Current US spelling results: `experiments/what-changed-ship/policy-renewal/metrics.json`; regenerated vectors: `sample-embeddings.json` in that evidence folder.
