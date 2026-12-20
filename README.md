# ma-bid-pricing-agent

AI agent for M&A bid pricing.

## Development
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check . && pytest
```

## CI/CD
Every push and pull request to `main` runs lint + tests via GitHub Actions (`.github/workflows/ci.yml`).
Work on a branch, open a PR, merge when CI is green.
