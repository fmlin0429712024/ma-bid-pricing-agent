"""Package the skills and agents as an installable Claude Code plugin.

python scripts/build_plugin.py  ->  dist/ma-bid-pricing/ and dist/ma-bid-pricing-<version>.zip

This is the project's "CD": no cloud, a versioned plugin anyone can install locally.
The skills call the `mabid` CLI, so users also `pip install` this repo (see README).
"""

import json
import shutil
from pathlib import Path

from ma_bid_pricing_agent import __version__

ROOT = Path(__file__).parents[1]
OUT = ROOT / "dist" / "ma-bid-pricing"
shutil.rmtree(OUT, ignore_errors=True)
(OUT / ".claude-plugin").mkdir(parents=True)
shutil.copytree(ROOT / ".claude" / "skills", OUT / "skills")
shutil.copytree(ROOT / ".claude" / "agents", OUT / "agents")
(OUT / ".claude-plugin" / "plugin.json").write_text(json.dumps({
    "name": "ma-bid-pricing",
    "version": __version__,
    "description": "Medicare Advantage + Part D bid pricing skills and agents (synthetic data, "
                   "independent reference build).",
    "author": {"name": "Forest Lin"},
    "repository": "https://github.com/fmlin0429712024/ma-bid-pricing-agent",
    "license": "MIT",
}, indent=2) + "\n")
zip_path = shutil.make_archive(str(ROOT / "dist" / f"ma-bid-pricing-{__version__}"), "zip",
                               OUT.parent, OUT.name)
print(zip_path)
