# Sources and measured claims

Verified December 12, 2026.

## Problem quote

> double-checked that the documents you are being asked to sign are correct.

Source: CFPB (mortgage closing guidance)
URL: https://www.consumerfinance.gov/owning-a-home/close/review-documents-before-closing/
Publication/modified date: August 21, 2025. Accessed December 12, 2026.

The before/after is fictional frozen sample input, not a reported real incident.

## Measured evidence

Frozen results: `experiments/what-changed-before-you-sign/metrics.json`, `raw.json`, and `RESULTS.md`.
HobbyLM-Embed caught 12/14 meaning changes; same-meaning false alarms 0/6; review pairs 12; word-diff edited clause occurrences 34; numeric catches 5/5. These counts are not reading-time measurements.

No language model is used. Shared helper check failed; no domain-specific helper pass exists. No performance claim from a test below 75% is shown up front. Threshold 0.85, floor 0.74, model limit 512 tokens, input limit 20,000 characters and upload limit 15 MB are configuration, not measured accuracy.

Current US spelling results: `experiments/what-changed-ship/before-you-sign/metrics.json`; regenerated vectors: `sample-embeddings.json` in that evidence folder.
