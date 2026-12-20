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
| Completion factor (IBNR) | WS1 | `engine/ibnr.py` |
| Base experience → contract year | WS1 | `engine/projection.py` |
| Experience vs manual rate | WS2 | `engine/credibility.py` |
| Cost sharing, induced utilization | WS3 | `engine/ma_bid.py` |
| Revenue requirement (margin) | WS4 | `engine/ma_bid.py` |
| Benchmark, rebate, premium | WS5–6 | `engine/ma_bid.py` |
| Goal seek (replaces Excel macro) | — | `engine/goal_seek.py` |
| Part D bid | PD WS1–2, Summary | `engine/partd_bid.py` |
| Scenario & sensitivity | — | `engine/scenario.py` |

## Roadmap
- **v0.1.0:** baseline input → bid package JSON, skills + agents, CI.
- **v0.2.0:** IBNR completion factor, scenario & sensitivity, growth roadmap (README).
- **Next:** see "Where this can grow" in the README.
