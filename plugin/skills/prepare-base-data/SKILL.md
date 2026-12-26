---
name: prepare-base-data
description: Build or validate the actuarial baseline input (base-period experience by CMS BPT service category). Use before pricing, or when the user asks to create or change mock base data.
---

# Prepare base data

Phase 1 assumes operational data has already been summarized. This skill:

1. Validates the input against `${CLAUDE_PLUGIN_ROOT}/schemas/bid_input.schema.json`
   (`python -c "import json,jsonschema; ..."` or run `pytest -k schema`).
2. Sanity-checks each MA service category (a-q): utilization per 1,000 and unit
   cost must be positive; flag PMPMs that look implausible versus the manual rate.
3. **Completion (IBNR):** `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py ibnr ${CLAUDE_PLUGIN_ROOT}/data/mock/h9999_001_claims_triangle.json`; the
   completion factor goes into `base_period.completion_factor` (BPT WS1).
4. To regenerate the synthetic dataset: `python scripts/make_mock_data.py`.
5. Never introduce real data. Label anything new as SYNTHETIC.

Not built (see README "Where this can grow"): deriving this input from real operational
feeds (eligibility, claims, ESRD/hospice exclusion, risk score normalization).
