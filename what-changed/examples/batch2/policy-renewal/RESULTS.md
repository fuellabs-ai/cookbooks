# policy-renewal: US English rerun

Measured December 12, 2026 using the unchanged committed HEAD ONNX CPU engine, threshold 0.85 and floor 0.74. Only US spelling changed; key frozen before inference in FROZEN.json. Original December 11 results remain in experiments/what-changed-policy-renewal.

HobbyLM-Embed caught 12/15 planted meaning changes (80.0%). Same-meaning false alarms: 0/6. Review pairs: 11; word diff edited clause occurrences: 36. Numeric catches: 4/4. Gate: PASS. Counts are not reading time. No helper enabled.

## Misses and false alarms

- car-cover: Glass cover includes replacement windshields. → Glass cover excludes replacement windshields.
- home-cover: Water damage includes gradual pipe leaks. → Water damage excludes gradual pipe leaks.
- travel-cover: Medical cover includes mountain rescue. → Medical cover excludes mountain rescue.
