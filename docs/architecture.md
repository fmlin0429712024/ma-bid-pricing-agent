# Architecture

```
business goals (chat) ──> start-bid-analysis skill
                               │
            ┌──────────────────┼───────────────────┐
       ma-pricing agent   partd-pricing agent   bid-reviewer agent
            └──────── mabid engine (deterministic Python) ───────┘
                               │
        input JSON ──> bid_package JSON (contract) ──> CMS BPT .xlsm (Phase 2)
```

| Pipeline step | CMS MA BPT | Module |
|---|---|---|
| Base experience → contract year | WS1 | `engine/projection.py` |
| Experience vs manual rate | WS2 | `engine/credibility.py` |
| Cost sharing, induced utilization | WS3 | `engine/ma_bid.py` |
| Revenue requirement (margin) | WS4 | `engine/ma_bid.py` |
| Benchmark, rebate, premium | WS5–6 | `engine/ma_bid.py` |
| Goal seek (replaces Excel macro) | — | `engine/goal_seek.py` |
| Part D bid | PD WS1–2, Summary | `engine/partd_bid.py` |

## Roadmap
- **Phase 1 (this):** baseline input → bid package JSON, skills + agents, CI.
- **Phase 2:** mock operational warehouse → baseline input; publish JSON into BPT .xlsm.
- **Phase 3:** fuller CMS rules (DE#/non-DE#, rebate reallocation tiers, Part D reinsurance and risk corridors).
