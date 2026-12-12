# terms-update frozen test

## Pre-run pass bars

- Catch at least 80% of planted meaning changes (changed, added and removed).
- Flag at most 20% of same-meaning rewordings.
- Show fewer review items than the exact-counterpart word-diff baseline.
- Threshold 0.85, floor 0.74; no tuning.

A meaning change is caught when either its old or new gold clause appears in a changed/added/removed output. A same-meaning pair is a false alarm if either side appears in those outputs. Exact normalized text is used for attribution. Review count is the number of changed/added/removed output pairs. Baseline counts edited clause occurrences on both sides, as in the existing page; it is not a reading-time measurement. Numeric catches count gold changed pairs for which the paired output reason says numbers/dates differ. Unpaired removed/added numeric text is not a numeric-check catch.



## Results

The completed run is reported below; pre-run bars above are unchanged.

Measured once with the committed HEAD HTTP ONNX CPU engine on 2026-12-11. No thresholds, samples or gold changed.

Meaning changes caught: 14/15 (93.3%).

Same-meaning false alarms: 0/6 (0.0%).

Review items: 14; word-diff edited clause occurrences: 36.

Number-check catches: 3/3.

Ship bar: PASS.

## Every miss and false alarm

- streaming: changed: The household plan includes offline downloads. → The household plan excludes offline downloads.

## Page statistic wording and provenance

HobbyLM-Embed caught 14 of 15 planted meaning changes.

Recall was 93.3%; same-meaning false alarms were 0/6 (0.0%); review items were 14 versus 36 edited clause occurrences for word diff; number-check catches were 3/3.

The frozen ship bars were at least 80% recall, at most 20% same-meaning false alarms and fewer review items than word diff.



The web input limits, top-k counts and Python version are implementation settings, not population or performance statistics; runtime counts and cosine values are computed from the visitor input.

## Mechanical presentation note

The inherited recipe interprets the modal word may as the month May. Some shall-to-may pairs therefore receive a numbers/dates reason even though the gold marks them numeric:false. Those detections count toward recall but never toward the planted numeric denominator. The page uses a neutral wording-difference explanation for these pairs; raw outputs, counts, thresholds and keys are unchanged. No semantic accuracy improvement is claimed.

## Exact setup values

