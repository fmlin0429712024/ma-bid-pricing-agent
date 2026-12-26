# Architecture

```
business goals (chat) ──> start-bid-analysis skill
                               │
            ┌──────────────────┼───────────────────┐
       ma-pricing agent   partd-pricing agent   bid-reviewer agent
            └──────── mabid engine (deterministic Python) ───────┘
                               │
        use case ──> input JSON ──> bid_package JSON (contract) ──> CMS BPT .xlsm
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
| Part D by drug class | PD WS2 script types | `engine/partd_classes.py` |
| Use cases (goal → checks) | — | `cases.py`, `plugin/use_cases/` |
| Publish into MA BPT | header, WS1, WS2, WS4 inputs | `publish.py`, `plugin/schemas/bpt_ma_2027_cell_map.json` |
| Publish into PD BPT | WS2 script types, trends, credibility, admin, margin | `publish.py`, `plugin/schemas/bpt_pd_2027_cell_map.json` |
| Cell-level writer (no template damage) | — | `xlsx_patch.py` |

## Roadmap
- **v0.1.0:** baseline input → bid package JSON, skills + agents, CI.
- **v0.2.0:** IBNR completion factor, scenario & sensitivity, growth roadmap (README).
- **v0.3.0:** end to end: deterministic use cases (MA + Part D by drug class), golden tests, publish into the CMS BPT and reconcile with its formulas.
- **v0.4.0:** Part D end to end: publish into the PD BPT (reconciles to the cent), new-drug launch use case, in-place cell patching.
- **Next:** see "Where this can grow" in the README.
