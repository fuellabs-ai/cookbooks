# Sources and measured claims

Verified December 12, 2026.

## Problem quote

> Consumers shouldn’t have to jump through hoops to cancel subscriptions they don’t want

Source: Rohit Chopra, quoted by the CFPB
URL: https://www.consumerfinance.gov/archive/newsroom/cfpb-issues-guidance-to-root-out-tactics-which-charge-people-fees-for-subscriptions-they-dont-want/
Publication/modified date: January 19, 2023. Accessed December 12, 2026.

The before/after is fictional frozen sample input, not a reported real incident.

## Measured evidence

Frozen results: `experiments/what-changed-terms-update/metrics.json`, `raw.json`, and `RESULTS.md`.
HobbyLM-Embed caught 14/15 meaning changes; same-meaning false alarms 0/6; review pairs 14; word-diff edited clause occurrences 36; numeric catches 3/3. These counts are not reading-time measurements.

No language model is used. Shared helper check failed; no domain-specific helper pass exists. No performance claim from a test below 75% is shown up front. Threshold 0.85, floor 0.74, model limit 512 tokens, input limit 20,000 characters and upload limit 15 MB are configuration, not measured accuracy.
