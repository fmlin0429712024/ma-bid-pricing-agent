"""Package plugin/ as an installable Claude Code plugin.

python scripts/build_plugin.py  ->  dist/ma-bid-pricing/ and dist/ma-bid-pricing-<version>.zip

This is the project's "CD": no cloud, a versioned plugin anyone can install locally.
plugin/ is packaged exactly as it is, so what we test with `claude --plugin-dir ./plugin`
is what ships. Only the version is stamped from the Python package.
The engine ships inside plugin/scripts/, so the zip runs on its own: no clone, no pip install.
"""

import json
import shutil
from pathlib import Path

from ma_bid_pricing_agent import __version__

ROOT = Path(__file__).parents[1]
OUT = ROOT / "dist" / "ma-bid-pricing"
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(ROOT / "plugin", OUT, ignore=shutil.ignore_patterns("__pycache__", "out"))
manifest = OUT / ".claude-plugin" / "plugin.json"
meta = json.loads(manifest.read_text())
meta["version"] = __version__
manifest.write_text(json.dumps(meta, indent=2) + "\n")
zip_path = shutil.make_archive(str(ROOT / "dist" / f"ma-bid-pricing-{__version__}"), "zip",
                               OUT.parent, OUT.name)
print(zip_path)
