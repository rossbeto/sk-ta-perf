# sk-ta-perf

sk-ta-perf: generated from the skeletons catalog

Generated from the `ta-perf` template of the skeletons catalog, against the `py-fastapi` example.

> Generated in the catalog's generation pass (2026-11-28) and **not yet verified** by the catalog harness.

```bash
make setup ci                                  # static checks only
make load STAGE=local                          # a short load against http://127.0.0.1:14100
make load STAGE=stg TARGET_URL=https://...     # the baseline
```

| Stage | Users | Duration | p95 | Errors | Runs |
|---|---|---|---|---|---|
| local | 2 | 10 s | < 1000 ms | ≤ 5 % | by hand |
| ci | 5 | 30 s | < 800 ms | ≤ 1 % | after a ci deploy (smoke load) |
| stg | 50 | 5 min | < 400 ms | ≤ 0.5 % | before a release (baseline) |
| prod | 10 | 1 min | < 300 ms | ≤ 0.1 % | disabled (`enabled: false`); enable deliberately |

Thresholds live in `thresholds/<stage>.json` and drive both tools (Locust and k6).
