# Sources and measured claims

Verified December 12, 2026.

## Problem quote

> You’ll want to compare it to your Closing Disclosure.

Source: CFPB
URL: https://www.consumerfinance.gov/owning-a-home/close/review-documents-before-closing/
Publication/modified date: August 21, 2025. Accessed December 12, 2026.

The before/after block is fictional input from `ecommerce_supplier_spec`, not a reported real-world incident. Exact inputs and answer keys are retained in `experiments/what-changed-what-changed`.

## Measured evidence

Frozen results: `experiments/what-changed-what-changed/metrics.json`, `raw.json`, and `RESULTS.md`.
HobbyLM-Embed caught 18/18 meaning changes; same-meaning false alarms 1/16; review pairs 19; word-diff edited clause occurrences 59; numeric catches 8/8. These counts are not reading-time measurements.

No language model is used. Shared helper check failed; no domain-specific helper pass exists. No performance claim from a test below 75% is shown up front. Threshold 0.85, floor 0.74, model limit 512 tokens, input limit 20,000 characters and upload limit 15 MB are configuration, not measured accuracy.
