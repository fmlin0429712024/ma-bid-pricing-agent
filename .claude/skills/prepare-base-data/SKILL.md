---
name: prepare-base-data
description: Build or validate the actuarial baseline input (base-period experience by CMS BPT service category). Use before pricing, or when the user asks to create or change mock base data.
---

# Prepare base data

Phase 1 assumes operational data has already been summarized. This skill:

1. Validates the input against `schemas/bid_input.schema.json`
   (`python -c "import json,jsonschema; ..."` or run `pytest -k schema`).
2. Sanity-checks each MA service category (a-q): utilization per 1,000 and unit
   cost must be positive; flag PMPMs that look implausible versus the manual rate.
3. To regenerate the synthetic dataset: `python scripts/make_mock_data.py > data/mock/h9999_001.json`.
4. Never introduce real data. Label anything new as SYNTHETIC.

Phase 2 (not built yet): derive this input from a mock operational claims warehouse
(completion factors, ESRD/hospice exclusion, risk score normalization).
